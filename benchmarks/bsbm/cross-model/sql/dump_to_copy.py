#!/usr/bin/env python3
"""Stream one table of BSBM's MySQL dump (`generate -s sql`) as PostgreSQL COPY text: tab-separated, \\N for NULL.

  python3 dump_to_copy.py <dataset dir with 01ProductFeature.sql ... 10Review.sql> <table> | psql -c "COPY <table> FROM STDIN"

Values are copied as written in the dump. MySQL stores the date-only values of its datetime columns as midnight,
and PostgreSQL's timestamp does the same. BSBM's text comes from word lists with no escapes, tabs or newlines;
the parser and this script assert that.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'cypher'))
from convert_sql_dump import rows  # the INSERT parser shared with the graph and document conversions

FILES = {'productfeature': '01ProductFeature.sql', 'producttype': '02ProductType.sql', 'producer': '03Producer.sql',
         'product': '04Product.sql', 'producttypeproduct': '05ProductTypeProduct.sql',
         'productfeatureproduct': '06ProductFeatureProduct.sql', 'vendor': '07Vendor.sql', 'offer': '08Offer.sql',
         'person': '09Person.sql', 'review': '10Review.sql'}


def main(src, table):
    out = sys.stdout
    for v in rows(Path(src) / FILES[table], table):
        for x in v:
            assert x is None or ('\t' not in x and '\n' not in x and '\r' not in x), (table, v[:2])
        out.write('\t'.join('\\N' if x is None else x for x in v) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:])
