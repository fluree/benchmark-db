package benchmark.testdriver;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.apache.log4j.Level;
import org.apache.log4j.Logger;
import org.bson.Document;

import com.mongodb.ConnectionString;
import com.mongodb.MongoClientSettings;
import com.mongodb.client.MongoClient;
import com.mongodb.client.MongoClients;
import com.mongodb.client.MongoCursor;
import com.mongodb.client.MongoDatabase;

import benchmark.qualification.QueryResult;

/**
 * MongoDB for the BSBM test driver, used in its SQL mode (`-sql -dbdriver mongo`): same SQLParameterPool (numeric
 * ids, '@' placeholders), seed, warm-up and mix accounting as the MySQL/PostgreSQL runs; only the transport differs.
 * Official MongoDB Java driver (sync), one pooled connection per client thread, URL mongodb://host:port/<database>.
 *
 * A query file is the collection name on the first line, then an aggregation pipeline (JSON array). Each BSBM
 * placeholder is wrapped as %%@Name@%% (not $$, which is MongoDB's pipeline-variable prefix); after the driver's normal
 * text substitution every %%value%% becomes a typed BSON value (all digits -> integer, anything else -> string; dates
 * are written {"$date": %%...%%} in the pipeline).
 * Every document of every result is read and counted, like SQLConnection does with a ResultSet. Any error ends the
 * run, as in SQLConnection. bsbm.mongo.notimeout=true sends no maxTimeMS.
 */
public class MongoConnection implements ServerConnection {
	private static Logger logger = Logger.getLogger(MongoConnection.class);
	private static final Pattern PARAM = Pattern.compile("%%(.*?)%%");
	private final MongoClient client;
	private final MongoDatabase db;
	private final long timeoutMs;

	public MongoConnection(String serviceURL, int timeout, String transport) {
		if (!transport.equals("mongo"))
			throw new IllegalArgumentException("unknown MongoDB transport: " + transport);
		ConnectionString cs = new ConnectionString(serviceURL);
		client = MongoClients.create(MongoClientSettings.builder().applyConnectionString(cs)
				.applyToConnectionPoolSettings(b -> b.maxSize(1).minSize(1)).build());
		db = client.getDatabase(cs.getDatabase());
		timeoutMs = Boolean.getBoolean("bsbm.mongo.notimeout") ? 0 : timeout;
	}

	private int run(String queryString, int queryNr) {
		try {
			int nl = queryString.indexOf('\n');
			String collection = queryString.substring(0, nl).trim();
			Matcher m = PARAM.matcher(queryString.substring(nl + 1));
			StringBuffer json = new StringBuffer();
			while (m.find()) {
				String v = m.group(1);
				m.appendReplacement(json, Matcher.quoteReplacement(v.matches("-?[0-9]+") ? v : "\"" + v + "\""));
			}
			m.appendTail(json);
			List<Document> pipeline = Document.parse("{\"p\": " + json + "}").getList("p", Document.class);
			com.mongodb.client.AggregateIterable<Document> it = db.getCollection(collection).aggregate(pipeline);
			if (timeoutMs > 0)
				it = it.maxTime(timeoutMs, TimeUnit.MILLISECONDS);
			int n = 0;
			try (MongoCursor<Document> c = it.iterator()) {
				while (c.hasNext()) {
					c.next();
					n++;
				}
			}
			return n;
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
		client.close();
	}
}
