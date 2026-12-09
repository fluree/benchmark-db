package benchmark.testdriver;

/**
 * Connection factory for the cross-model runs of the BSBM test driver (bsbmtools 0.2) in its SQL mode
 * (`-sql -dbdriver <driver>`). The driver's two SQLConnection constructions call open() instead:
 *
 *   cypher-bolt      CypherConnection over Bolt (Neo4j, Memgraph)
 *   cypher-falkordb  CypherConnection over FalkorDB's Java client (RESP)
 *   mongo            MongoConnection (MongoDB Java driver)
 *   anything else    the toolkit's own SQLConnection with that JDBC driver class (MySQL, PostgreSQL), unchanged
 *
 * Everything else in SQL mode is the toolkit's: SQLParameterPool, '@' placeholders, seed, warm-up, timing and
 * result accounting. The Neo4j, FalkorDB and MongoDB clients keep non-daemon threads and the driver never closes
 * its connections, so for those the driver exits once it has printed its results (exitIfNotJdbc).
 */
public final class CrossModelConnections {
	private CrossModelConnections() {
	}

	static boolean isJdbc(String driver) {
		return driver == null || !(driver.startsWith("cypher-") || driver.equals("mongo"));
	}

	public static ServerConnection open(String url, int timeout, String driver) {
		if (driver.startsWith("cypher-"))
			return new CypherConnection(url, timeout, driver);
		if (driver.equals("mongo"))
			return new MongoConnection(url, timeout, driver);
		return new SQLConnection(url, timeout, driver);
	}

	public static void exitIfNotJdbc(String driver) {
		if (!isJdbc(driver)) {
			System.out.flush();
			System.exit(0);
		}
	}
}
