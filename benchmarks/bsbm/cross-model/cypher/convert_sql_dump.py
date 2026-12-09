#!/usr/bin/env python3
"""Convert BSBM's own relational dump (`generate -s sql`, the files the MySQL/PostgreSQL baselines load)
into a property graph: one node label per entity table, one relationship type per foreign key or link table.
Writes neo4j-admin `database import full` CSVs (header row in each file) plus counts.json.

  python3 convert_sql_dump.py <dataset dir with 01ProductFeature.sql ... 10Review.sql> <out dir>

Model (property names follow the SQL columns, so the Cypher queries read like the SQL ones):
  (:ProductType {nr,label,comment,publisher,publishDate})-[:SUBCLASS_OF]->(:ProductType)
  (:ProductFeature {nr,label,comment,publisher,publishDate})
  (:Producer {nr,label,comment,homepage,country,publisher,publishDate})
  (:Product {nr,label,comment,propertyNum1..6,propertyTex1..6,publisher,publishDate})
      -[:PRODUCER]->(:Producer), -[:TYPE]->(:ProductType), -[:FEATURE]->(:ProductFeature)
  (:Vendor {nr,label,comment,homepage,country,publisher,publishDate})
  (:Offer {nr,price,validFrom,validTo,deliveryDays,offerWebpage,publisher,publishDate})
      -[:PRODUCT]->(:Product), -[:VENDOR]->(:Vendor)
  (:Person {nr,name,mbox_sha1sum,country,publisher,publishDate})
  (:Review {nr,reviewDate,title,text,language,rating1..4,publisher,publishDate})
      -[:REVIEW_FOR]->(:Product), -[:REVIEWER]->(:Person)
NULL columns become absent properties (BSBM's optional values). The denormalised offer.producer and
review.producer columns are not carried over: in the graph they are one hop away (product -> producer).
BSBM's dump has no string escaping (all text comes from its word lists), which the parser asserts.
"""
import csv, json, sys
from pathlib import Path

def rows(path, table):
    """Yield tuples from `INSERT INTO `table` VALUES (...),(...);` statements. Values: int/float, NULL, '...'."""
    data = path.read_text(encoding='utf-8')
    head = f'INSERT INTO `{table}` VALUES '
    pos = 0
    while True:
        i = data.find(head, pos)
        if i < 0: return
        j = i + len(head); n = len(data)
        while True:
            assert data[j] == '(', (table, data[j:j + 40])
            j += 1; vals = []
            while True:
                if data[j] == "'":
                    k = data.index("'", j + 1); s = data[j + 1:k]
                    assert '\\' not in s, (table, s[:80]); vals.append(s); j = k + 1
                else:
                    k = j
                    while data[k] not in ',)': k += 1
                    tok = data[j:k].strip(); j = k
                    vals.append(None if tok.upper() == 'NULL' else tok)
                if data[j] == ',': j += 1; continue
                assert data[j] == ')'; j += 1; break
            yield vals
            while j < n and data[j] in ' \n\r\t': j += 1
            if data[j] == ',': j += 1; continue
            assert data[j] == ';', (table, data[j:j + 40]); pos = j + 1; break

def dt(v):  # SQL datetime ('YYYY-MM-DD' in BSBM's dump, or 'YYYY-MM-DD HH:MM:SS') -> ISO local datetime with time
    if v is None: return None
    v = v.replace(' ', 'T')
    return v if 'T' in v else v + 'T00:00:00'

# table -> (file, label, [(column, header, transform)])  columns in SQL column order; None header = drop/relationship only
I, F, S = 'int', 'float', 'string'
TABLES = {
    'productfeature': ('01ProductFeature.sql', 'ProductFeature', [('nr', 'nr:ID(ProductFeature)', I), ('label', 'label', S), ('comment', 'comment', S), ('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'producttype': ('02ProductType.sql', 'ProductType', [('nr', 'nr:ID(ProductType)', I), ('label', 'label', S), ('comment', 'comment', S), ('parent', None, I), ('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'producer': ('03Producer.sql', 'Producer', [('nr', 'nr:ID(Producer)', I), ('label', 'label', S), ('comment', 'comment', S), ('homepage', 'homepage', S), ('country', 'country', S), ('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'product': ('04Product.sql', 'Product', [('nr', 'nr:ID(Product)', I), ('label', 'label', S), ('comment', 'comment', S), ('producer', None, I)]
                + [(f'propertyNum{k}', f'propertyNum{k}:int', I) for k in range(1, 7)] + [(f'propertyTex{k}', f'propertyTex{k}', S) for k in range(1, 7)]
                + [('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'producttypeproduct': ('05ProductTypeProduct.sql', None, [('product', None, I), ('productType', None, I)]),
    'productfeatureproduct': ('06ProductFeatureProduct.sql', None, [('product', None, I), ('productFeature', None, I)]),
    'vendor': ('07Vendor.sql', 'Vendor', [('nr', 'nr:ID(Vendor)', I), ('label', 'label', S), ('comment', 'comment', S), ('homepage', 'homepage', S), ('country', 'country', S), ('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'offer': ('08Offer.sql', 'Offer', [('nr', 'nr:ID(Offer)', I), ('product', None, I), ('producer', None, I), ('vendor', None, I), ('price', 'price:double', F), ('validFrom', 'validFrom:localdatetime', 'dt'), ('validTo', 'validTo:localdatetime', 'dt'), ('deliveryDays', 'deliveryDays:int', I), ('offerWebpage', 'offerWebpage', S), ('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'person': ('09Person.sql', 'Person', [('nr', 'nr:ID(Person)', I), ('name', 'name', S), ('mbox_sha1sum', 'mbox_sha1sum', S), ('country', 'country', S), ('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
    'review': ('10Review.sql', 'Review', [('nr', 'nr:ID(Review)', I), ('product', None, I), ('producer', None, I), ('person', None, I), ('reviewDate', 'reviewDate:localdatetime', 'dt'), ('title', 'title', S), ('text', 'text', S), ('language', 'language', S)]
               + [(f'rating{k}', f'rating{k}:int', I) for k in range(1, 5)] + [('publisher', 'publisher:int', I), ('publishDate', 'publishDate:date', S)]),
}
# relationship type -> (source table, start column, start id space, end column, end id space)
RELS = {
    'SUBCLASS_OF': ('producttype', 'nr', 'ProductType', 'parent', 'ProductType'),
    'PRODUCER': ('product', 'nr', 'Product', 'producer', 'Producer'),
    'TYPE': ('producttypeproduct', 'product', 'Product', 'productType', 'ProductType'),
    'FEATURE': ('productfeatureproduct', 'product', 'Product', 'productFeature', 'ProductFeature'),
    'PRODUCT': ('offer', 'nr', 'Offer', 'product', 'Product'),
    'VENDOR': ('offer', 'nr', 'Offer', 'vendor', 'Vendor'),
    'REVIEW_FOR': ('review', 'nr', 'Review', 'product', 'Product'),
    'REVIEWER': ('review', 'nr', 'Review', 'person', 'Person'),
}

def main(src, out):
    src, out = Path(src), Path(out); out.mkdir(parents=True, exist_ok=True)
    counts = {}
    rel_writers = {}
    for rt, (t, sc, ss, ec, es) in RELS.items():
        f = (out / f'rel_{rt}.csv').open('w', newline='', encoding='utf-8'); w = csv.writer(f)
        w.writerow([f':START_ID({ss})', f':END_ID({es})']); rel_writers[rt] = (f, w, t, sc, ec); counts[rt] = 0
    for t, (fname, label, cols) in TABLES.items():
        names = [c[0] for c in cols]; keep = [k for k, c in enumerate(cols) if c[1]]
        nf = nw = None
        if label:
            nf = (out / f'node_{label}.csv').open('w', newline='', encoding='utf-8'); nw = csv.writer(nf)
            nw.writerow([cols[k][1] for k in keep]); counts[label] = 0
        mine = [(rt, w, names.index(sc), names.index(ec)) for rt, (f, w, tt, sc, ec) in rel_writers.items() if tt == t]
        nrows = 0
        for v in rows(src / fname, t):
            assert len(v) == len(cols), (t, len(v), len(cols), v[:3])
            nrows += 1
            if nw:
                nw.writerow(['' if v[k] is None else (dt(v[k]) if cols[k][2] == 'dt' else v[k]) for k in keep]); counts[label] += 1
            for rt, w, a, b in mine:
                if v[a] is not None and v[b] is not None:
                    w.writerow([v[a], v[b]]); counts[rt] += 1
        counts['rows:' + t] = nrows
        if nf: nf.close()
        print(t, nrows, flush=True)
    for f, *_ in rel_writers.values(): f.close()
    (out / 'counts.json').write_text(json.dumps(counts, indent=1) + '\n'); print(json.dumps(counts))

if __name__ == '__main__':
    main(*sys.argv[1:])
