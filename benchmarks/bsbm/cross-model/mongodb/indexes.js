// Secondary indexes = the relational baselines' foreign-key / link-table indexes (primary keys are _id).
const d = db.getSiblingDB('bsbm');
d.products.createIndex({types: 1});        // producttypeproduct (productType, product)
d.products.createIndex({features: 1});     // productfeatureproduct (productFeature, product)
d.products.createIndex({producer: 1});     // product (producer)
d.offers.createIndex({product: 1});        // offer (product)
d.offers.createIndex({vendor: 1});         // offer (vendor)
d.reviews.createIndex({product: 1});       // review (product)
d.reviews.createIndex({person: 1});        // review (person)
printjson(d.getCollectionNames().map(c => [c, d[c].countDocuments(), d[c].getIndexes().map(i => i.name)]));
