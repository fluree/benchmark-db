#!/usr/bin/env python3
"""Convert BSBM's own relational dump (`generate -s sql`, the files the MySQL/PostgreSQL baselines load) into MongoDB
collections (one JSON document per line, MongoDB extended JSON for dates), modelled the way MongoDB's schema guidance
recommends: bounded, read-together lists embedded; large or independently growing collections referenced.

  python3 convert_mongo.py <dataset dir with 01ProductFeature.sql ... 10Review.sql> <out dir>

  producttypes   {_id: nr, label, comment, parent, publisher, publishDate}
  productfeatures{_id: nr, label, comment, publisher, publishDate}
  producers      {_id: nr, label, comment, homepage, country, publisher, publishDate}
  products       {_id: nr, label, comment, producer, propertyNum1..6, propertyTex1..6, publisher, publishDate,
                  types: [productType nr], features: [productFeature nr]}      <- the two link tables, embedded
  vendors        {_id: nr, label, comment, homepage, country, publisher, publishDate}
  offers         {_id: nr, product, vendor, price, validFrom, validTo, deliveryDays, offerWebpage, publisher, publishDate}
  persons        {_id: nr, name, mbox_sha1sum, country, publisher, publishDate}
  reviews        {_id: nr, product, person, reviewDate, title, text, language, rating1..4, publisher, publishDate}
NULL columns are omitted (BSBM's optional values). As in the Cypher graph, the denormalised offer.producer and
review.producer columns are not carried over (the product holds its producer).
"""
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'cypher'))
from convert_sql_dump import rows  # same INSERT parser as the property-graph conversion

def date(v):  # 'YYYY-MM-DD' or 'YYYY-MM-DD HH:MM:SS' -> extended JSON date (UTC, as the SQL engines compare naive values)
    v = v.replace(' ', 'T'); v = v if 'T' in v else v + 'T00:00:00'
    return {'$date': v + 'Z'}

I, F, S, D = int, float, str, date
COLS = {  # SQL column order -> (field or None to drop, type)
    'productfeature': [('_id', I), ('label', S), ('comment', S), ('publisher', I), ('publishDate', D)],
    'producttype': [('_id', I), ('label', S), ('comment', S), ('parent', I), ('publisher', I), ('publishDate', D)],
    'producer': [('_id', I), ('label', S), ('comment', S), ('homepage', S), ('country', S), ('publisher', I), ('publishDate', D)],
    'product': [('_id', I), ('label', S), ('comment', S), ('producer', I)] + [(f'propertyNum{k}', I) for k in range(1, 7)]
               + [(f'propertyTex{k}', S) for k in range(1, 7)] + [('publisher', I), ('publishDate', D)],
    'vendor': [('_id', I), ('label', S), ('comment', S), ('homepage', S), ('country', S), ('publisher', I), ('publishDate', D)],
    'offer': [('_id', I), ('product', I), (None, I), ('vendor', I), ('price', F), ('validFrom', D), ('validTo', D), ('deliveryDays', I),
              ('offerWebpage', S), ('publisher', I), ('publishDate', D)],
    'person': [('_id', I), ('name', S), ('mbox_sha1sum', S), ('country', S), ('publisher', I), ('publishDate', D)],
    'review': [('_id', I), ('product', I), (None, I), ('person', I), ('reviewDate', D), ('title', S), ('text', S), ('language', S)]
              + [(f'rating{k}', I) for k in range(1, 5)] + [('publisher', I), ('publishDate', D)],
}
FILES = {'productfeature': '01ProductFeature.sql', 'producttype': '02ProductType.sql', 'producer': '03Producer.sql',
         'product': '04Product.sql', 'vendor': '07Vendor.sql', 'offer': '08Offer.sql', 'person': '09Person.sql', 'review': '10Review.sql'}
COLL = {'productfeature': 'productfeatures', 'producttype': 'producttypes', 'producer': 'producers', 'product': 'products',
        'vendor': 'vendors', 'offer': 'offers', 'person': 'persons', 'review': 'reviews'}

def doc(cols, v):
    assert len(v) == len(cols), (len(v), len(cols), v[:3])
    return {f: t(x) for (f, t), x in zip(cols, v) if f and x is not None}

def main(src, out):
    src, out = Path(src), Path(out); out.mkdir(parents=True, exist_ok=True)
    links = {'types': defaultdict(list), 'features': defaultdict(list)}
    counts = {}
    for t, fname, key in (('producttypeproduct', '05ProductTypeProduct.sql', 'types'), ('productfeatureproduct', '06ProductFeatureProduct.sql', 'features')):
        n = 0
        for p, x in rows(src / fname, t):
            links[key][int(p)].append(int(x)); n += 1
        counts['rows:' + t] = n
    for t, fname in FILES.items():
        n = 0
        with (out / f'{COLL[t]}.json').open('w', encoding='utf-8') as f:
            for v in rows(src / fname, t):
                d = doc(COLS[t], v)
                if t == 'product':
                    d['types'] = links['types'].get(d['_id'], []); d['features'] = links['features'].get(d['_id'], [])
                f.write(json.dumps(d, separators=(',', ':')) + '\n'); n += 1
        counts['rows:' + t] = n; print(t, n, flush=True)
    counts['embedded:types'] = sum(map(len, links['types'].values())); counts['embedded:features'] = sum(map(len, links['features'].values()))
    (out / 'counts.json').write_text(json.dumps(counts, indent=1) + '\n'); print(json.dumps(counts))

if __name__ == '__main__':
    main(*sys.argv[1:])
