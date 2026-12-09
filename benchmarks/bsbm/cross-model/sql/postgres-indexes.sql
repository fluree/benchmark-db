-- The same indexes as the MySQL store: BSBM's primary keys and its indexes on product(producer), offer(product),
-- offer(vendor), review(product) and review(person), plus the two link-table indexes in mysql-indexes.sql.
ALTER TABLE productfeature ADD PRIMARY KEY (nr);
ALTER TABLE producttype ADD PRIMARY KEY (nr);
ALTER TABLE producer ADD PRIMARY KEY (nr);
ALTER TABLE product ADD PRIMARY KEY (nr);
CREATE INDEX product_producer ON product (producer);
ALTER TABLE producttypeproduct ADD PRIMARY KEY (product, productType);
CREATE INDEX ptp_type ON producttypeproduct (productType, product);
ALTER TABLE productfeatureproduct ADD PRIMARY KEY (product, productFeature);
CREATE INDEX pfp_feature ON productfeatureproduct (productFeature, product);
ALTER TABLE vendor ADD PRIMARY KEY (nr);
ALTER TABLE offer ADD PRIMARY KEY (nr);
CREATE INDEX offer_product ON offer (product);
CREATE INDEX offer_vendor ON offer (vendor);
ALTER TABLE person ADD PRIMARY KEY (nr);
ALTER TABLE review ADD PRIMARY KEY (nr);
CREATE INDEX review_product ON review (product);
CREATE INDEX review_person ON review (person);
GRANT SELECT ON ALL TABLES IN SCHEMA public TO bsbm;
