package benchmark.testdriver;

import java.net.URI;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.apache.log4j.Level;
import org.apache.log4j.Logger;
import org.neo4j.driver.AuthToken;
import org.neo4j.driver.AuthTokens;
import org.neo4j.driver.Config;
import org.neo4j.driver.Driver;
import org.neo4j.driver.GraphDatabase;
import org.neo4j.driver.Result;
import org.neo4j.driver.Session;
import org.neo4j.driver.SessionConfig;
import org.neo4j.driver.TransactionConfig;

import benchmark.qualification.QueryResult;

/**
 * Cypher for the BSBM test driver, used in its SQL mode (`-sql -dbdriver cypher-bolt|cypher-falkordb`): same
 * SQLParameterPool (numeric ids, '@' placeholders), seed, warm-up and mix accounting as the MySQL/PostgreSQL
 * runs; only the transport differs. One connection per client thread; every record of every result is read
 * and counted, like SQLConnection does with a ResultSet. Any error ends the run, as in SQLConnection.
 *
 *  cypher-bolt      Neo4j Java driver over Bolt (Neo4j, Memgraph); URL bolt://host:port; auto-commit transactions.
 *  cypher-falkordb  FalkorDB's official Java client (jfalkordb, RESP GRAPH.QUERY); URL redis://host:port/graph.
 *
 * Parameters: the query templates wrap each BSBM placeholder as $$@Name@$$. After the driver's normal text
 * substitution this connection turns every $$value$$ into a query parameter ($p0, $p1, ...; all-digit values
 * as integers, everything else as strings), so the query text is constant per template and the engine can
 * reuse its parsed/planned query, as Cypher applications do. Values and their sequence are unchanged.
 *
 * System properties: bsbm.cypher.user / bsbm.cypher.password (Bolt; default: no auth), bsbm.cypher.database
 * (Bolt; default: server default), bsbm.cypher.notimeout=true to send no query timeout.
 */
public class CypherConnection implements ServerConnection {
	private static Logger logger = Logger.getLogger(CypherConnection.class);
	private static final Pattern PARAM = Pattern.compile("\\$\\$(.*?)\\$\\$");

	private interface Backend {
		int run(String text, Map<String, Object> params);
		void close();
	}

	private final Backend backend;

	public CypherConnection(String serviceURL, int timeout, String transport) {
		long timeoutMs = Boolean.getBoolean("bsbm.cypher.notimeout") ? 0 : timeout;
		if (transport.equals("cypher-bolt"))
			backend = bolt(serviceURL, timeoutMs);
		else if (transport.equals("cypher-falkordb"))
			backend = falkordb(serviceURL, timeoutMs);
		else
			throw new IllegalArgumentException("unknown Cypher transport: " + transport);
	}

	private static Backend bolt(String url, long timeoutMs) {
		String user = System.getProperty("bsbm.cypher.user");
		AuthToken auth = user == null ? AuthTokens.none() : AuthTokens.basic(user, System.getProperty("bsbm.cypher.password", ""));
		final Driver driver = GraphDatabase.driver(url, auth, Config.builder().withMaxConnectionPoolSize(1).build());
		driver.verifyConnectivity();
		String db = System.getProperty("bsbm.cypher.database");
		final Session session = driver.session(db == null ? SessionConfig.defaultConfig() : SessionConfig.forDatabase(db));
		final TransactionConfig tx = timeoutMs > 0 ? TransactionConfig.builder().withTimeout(Duration.ofMillis(timeoutMs)).build() : TransactionConfig.empty();
		return new Backend() {
			public int run(String text, Map<String, Object> params) {
				Result result = session.run(new org.neo4j.driver.Query(text, params), tx);
				int n = 0;
				while (result.hasNext()) {
					result.next();
					n++;
				}
				result.consume();
				return n;
			}
			public void close() {
				session.close();
				driver.close();
			}
		};
	}

	private static Backend falkordb(String url, final long timeoutMs) {
		URI u = URI.create(url);
		final com.falkordb.Driver driver = com.falkordb.FalkorDB.driver(u.getHost(), u.getPort());
		final com.falkordb.Graph graph = driver.graph(u.getPath().replaceFirst("^/", ""));
		return new Backend() {
			public int run(String text, Map<String, Object> params) {
				com.falkordb.ResultSet rs = timeoutMs > 0 ? graph.query(text, params, timeoutMs) : graph.query(text, params);
				int n = 0;
				for (com.falkordb.Record r : rs)
					n++;
				return n;
			}
			public void close() {
				try { graph.close(); } catch (Exception e) { }
				driver.close();
			}
		};
	}

	private int run(String queryString, int queryNr) {
		try {
			Map<String, Object> params = new HashMap<String, Object>();
			Matcher m = PARAM.matcher(queryString);
			StringBuffer text = new StringBuffer();
			while (m.find()) {
				String v = m.group(1), name = "p" + params.size();
				params.put(name, v.matches("-?[0-9]+") ? (Object) Long.valueOf(v) : v);
				m.appendReplacement(text, Matcher.quoteReplacement("$" + name));
			}
			m.appendTail(text);
			return backend.run(text.toString(), params);
		} catch (RuntimeException e) {
			e.printStackTrace();
			System.err.println("\n\nError for Query " + queryNr + ":\n\n" + queryString);
			System.exit(-1);
			return -1;
		}
	}

	public void executeQuery(Query query, byte queryType) {
		String queryString = query.getQueryString();
		QueryMix queryMix = query.getQueryMix();
		long start = System.nanoTime();
		int resultCount = run(queryString, query.getNr());
		double timeInSeconds = (System.nanoTime() - start) / 1e9;
		int queryMixRun = queryMix.getRun() + 1;
		if (logger.isEnabledFor(Level.ALL) && queryType != 3 && queryMixRun > 0)
			logger.log(Level.ALL, "Query " + query.getNr() + ": " + timeInSeconds + " s, " + resultCount + " results\n" + queryString);
		queryMix.setCurrent(resultCount, timeInSeconds);
	}

	public void executeQuery(CompiledQuery query, CompiledQueryMix queryMix) {
		String queryString = query.getQueryString();
		long start = System.nanoTime();
		int resultCount = run(queryString, query.getNr());
		double timeInSeconds = (System.nanoTime() - start) / 1e9;
		int queryMixRun = queryMix.getRun() + 1;
		if (logger.isEnabledFor(Level.ALL) && query.getQueryType() != 3 && queryMixRun > 0)
			logger.log(Level.ALL, "Query " + query.getNr() + ": " + timeInSeconds + " s, " + resultCount + " results\n" + queryString);
		queryMix.setCurrent(resultCount, timeInSeconds);
	}

	public QueryResult executeValidation(Query query, byte queryType) {
		return null;
	}

	public void close() {
		backend.close();
	}
}
