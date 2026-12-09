FalkorDB overrides (same query numbers, same semantics; per-query result counts are checked against the portable set).
Dialect:
- Q3, Q4: FalkorDB has no `EXISTS { ... }` subquery; the same existence test is written as a pattern predicate.
- Q7, Q10: FalkorDB's bulk loader has no temporal column type, so validTo is stored as an ISO-8601 string
  (`YYYY-MM-DDThh:mm:ss`, orders chronologically); the date filter compares strings, not `localdatetime(...)`.
Planner (these only help FalkorDB):
- Q8, Q10: with the filter in the MATCH's WHERE, FalkorDB starts from a label scan of the filtered node (all
  Reviews / all Vendors) instead of the indexed product; the filter is applied after the traversal with `WITH`.
- Q7: inside a multi-hop OPTIONAL MATCH FalkorDB walks from every Vendor / Person (all offers / reviews) back to the
  bound product. Each OPTIONAL MATCH is a single hop from a bound node instead, with the vendor-country test as a
  pattern predicate. Equivalent because every offer has exactly one vendor and every review exactly one reviewer.
