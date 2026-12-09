-- BSBM's MySQL schema (generate -s sql) in PostgreSQL types. The database uses the C collation, the equivalent of
-- the dump's utf8_bin byte-order comparison.
CREATE TABLE productfeature (nr int NOT NULL, label varchar(100), comment varchar(2000), publisher int, publishDate date);
CREATE TABLE producttype (nr int NOT NULL, label varchar(100), comment varchar(2000), parent int, publisher int, publishDate date);
CREATE TABLE producer (nr int NOT NULL, label varchar(100), comment varchar(2000), homepage varchar(100), country char(2), publisher int, publishDate date);
CREATE TABLE product (nr int NOT NULL, label varchar(100), comment varchar(2000), producer int,
  propertyNum1 int, propertyNum2 int, propertyNum3 int, propertyNum4 int, propertyNum5 int, propertyNum6 int,
  propertyTex1 varchar(250), propertyTex2 varchar(250), propertyTex3 varchar(250), propertyTex4 varchar(250), propertyTex5 varchar(250), propertyTex6 varchar(250),
  publisher int, publishDate date);
CREATE TABLE producttypeproduct (product int NOT NULL, productType int NOT NULL);
CREATE TABLE productfeatureproduct (product int NOT NULL, productFeature int NOT NULL);
CREATE TABLE vendor (nr int NOT NULL, label varchar(100), comment varchar(2000), homepage varchar(100), country char(2), publisher int, publishDate date);
CREATE TABLE offer (nr int NOT NULL, product int, producer int, vendor int, price double precision, validFrom timestamp, validTo timestamp,
  deliveryDays int, offerWebpage varchar(100), publisher int, publishDate date);
CREATE TABLE person (nr int NOT NULL, name varchar(30), mbox_sha1sum char(40), country char(2), publisher int, publishDate date);
CREATE TABLE review (nr int NOT NULL, product int, producer int, person int, reviewDate timestamp, title varchar(200), text text,
  language char(2), rating1 int, rating2 int, rating3 int, rating4 int, publisher int, publishDate date);
