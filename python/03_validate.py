"""Validate cleaned Olist outputs before staging and warehouse loads."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation
import csv, json

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'processed'
PROFILE=ROOT/'data'/'profile'
cleaning=json.loads((PROFILE/'olist_cleaning_report.json').read_text())
EXPECTED={
'olist_customers_dataset':['customer_id','customer_unique_id','customer_zip_code_prefix','customer_city','customer_state'],
'olist_geolocation_dataset':['geolocation_zip_code_prefix','geolocation_lat','geolocation_lng','geolocation_city','geolocation_state'],
'olist_order_items_dataset':['order_id','order_item_id','product_id','seller_id','shipping_limit_date','price','freight_value'],
'olist_order_payments_dataset':['order_id','payment_sequential','payment_type','payment_installments','payment_value'],
'olist_order_reviews_dataset':['review_id','order_id','review_score','review_comment_title','review_comment_message','review_creation_date','review_answer_timestamp'],
'olist_orders_dataset':['order_id','customer_id','order_status','order_purchase_timestamp','order_approved_at','order_delivered_carrier_date','order_delivered_customer_date','order_estimated_delivery_date'],
'olist_products_dataset':['product_id','product_category_name','product_name_lenght','product_description_lenght','product_photos_qty','product_weight_g','product_length_cm','product_height_cm','product_width_cm'],
'olist_sellers_dataset':['seller_id','seller_zip_code_prefix','seller_city','seller_state'],
'product_category_name_translation':['product_category_name','product_category_name_english']}

def scan(name, key_cols=None, keep_cols=None):
    path=DATA/(name+'.csv'); seen=set(); rows=0; exact=None; blank_counts={}; sample={c:set() for c in (keep_cols or [])}; duplicate_keys=0
    with path.open(newline='',encoding='utf-8') as f:
        r=csv.DictReader(f); cols=r.fieldnames or []
        if cols!=EXPECTED[name]: raise ValueError(f'{name}: column schema mismatch: {cols}')
        for row in r:
            rows+=1
            key=tuple((row.get(c) or '').strip() for c in key_cols) if key_cols else None
            if key is not None:
                if key in seen: duplicate_keys+=1
                seen.add(key)
            for c in cols:
                if not (row.get(c) or '').strip(): blank_counts[c]=blank_counts.get(c,0)+1
            for c in sample:
                sample[c].add((row.get(c) or '').strip())
    return rows,seen,duplicate_keys,blank_counts,sample
checks=[]; table_results={}; sets={}
KEYS={'olist_customers_dataset':['customer_id'],'olist_order_items_dataset':['order_id','order_item_id'],'olist_order_payments_dataset':['order_id','payment_sequential'],'olist_products_dataset':['product_id'],'olist_sellers_dataset':['seller_id'],'olist_orders_dataset':['order_id'],'product_category_name_translation':['product_category_name']}
for name in EXPECTED:
    rows,keys,dups,blanks,samples=scan(name,KEYS.get(name))
    expected=cleaning['tables'][name]['output_rows']
    ok=rows==expected and (name=='olist_geolocation_dataset' or dups==0)
    label=f'{name}: expected row count' if name=='olist_geolocation_dataset' else f'{name}: expected rows and key uniqueness'
    checks.append({'check':label,'status':'PASS' if ok else 'FAIL','rows':rows,'expected_rows':expected,'duplicate_key_rows':None if name=='olist_geolocation_dataset' else dups})
    table_results[name]={'rows':rows,'duplicate_key_rows':dups,'blank_counts':blanks}
    if name in ('olist_customers_dataset','olist_orders_dataset','olist_products_dataset','olist_sellers_dataset','product_category_name_translation'):
        sets[name]={k[0] for k in keys}
# Reviews deliberately use row grain, not review_id alone; compound id is unique in this source.
rows,review_ids,review_id_dups,blanks,_=scan('olist_order_reviews_dataset',['review_id'])
review_comp=set(); duplicate_combo=0
with (DATA/'olist_order_reviews_dataset.csv').open(newline='',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        key=(r['review_id'],r['order_id'])
        if key in review_comp: duplicate_combo+=1
        review_comp.add(key)
checks.append({'check':'reviews: review_id + order_id row key','status':'PASS' if duplicate_combo==0 else 'FAIL','rows':rows,'duplicate_key_rows':duplicate_combo,'distinct_review_ids':len(review_ids),'repeated_review_id_rows':review_id_dups})
# Relationship checks (each child must point to its stated parent table).
def unmatched(name, fk, parent_set, target):
    misses=0
    with (DATA/(name+'.csv')).open(newline='',encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r[fk] not in parent_set: misses+=1
    checks.append({'check':f'{name}.{fk} -> {target}','status':'PASS' if misses==0 else 'FAIL','unmatched_rows':misses})
orders=sets['olist_orders_dataset']; customers=sets['olist_customers_dataset']
products=sets['olist_products_dataset']; sellers=sets['olist_sellers_dataset']
unmatched('olist_orders_dataset','customer_id',customers,'customers.customer_id')
for child in ['olist_order_items_dataset','olist_order_payments_dataset','olist_order_reviews_dataset']:
    unmatched(child,'order_id',orders,f'orders.order_id')
unmatched('olist_order_items_dataset','product_id',products,'products.product_id')
unmatched('olist_order_items_dataset','seller_id',sellers,'sellers.seller_id')
# Date/numeric parsing and documented domain checks.
parse_errors={}; invalid_scores=0; invalid_payment_values=0; invalid_item_values=0; invalid_order_date=0
with (DATA/'olist_orders_dataset.csv').open(newline='',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        try: datetime.strptime(r['order_purchase_timestamp'],'%Y-%m-%d %H:%M:%S')
        except ValueError: invalid_order_date+=1
checks.append({'check':'orders: purchase timestamp present and valid','status':'PASS' if invalid_order_date==0 else 'FAIL','invalid_rows':invalid_order_date})
with (DATA/'olist_order_reviews_dataset.csv').open(newline='',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        try:
            score=int(r['review_score'])
            if score<1 or score>5: invalid_scores+=1
        except ValueError: invalid_scores+=1
checks.append({'check':'reviews: score is integer from 1 through 5','status':'PASS' if invalid_scores==0 else 'FAIL','invalid_rows':invalid_scores})
with (DATA/'olist_order_payments_dataset.csv').open(newline='',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        try:
            if Decimal(r['payment_value'])<0: invalid_payment_values+=1
        except InvalidOperation: invalid_payment_values+=1
checks.append({'check':'payments: payment_value numeric and nonnegative','status':'PASS' if invalid_payment_values==0 else 'FAIL','invalid_rows':invalid_payment_values})
with (DATA/'olist_order_items_dataset.csv').open(newline='',encoding='utf-8') as f:
    for r in csv.DictReader(f):
        try:
            if Decimal(r['price'])<0 or Decimal(r['freight_value'])<0: invalid_item_values+=1
        except InvalidOperation: invalid_item_values+=1
checks.append({'check':'order items: price and freight numeric and nonnegative','status':'PASS' if invalid_item_values==0 else 'FAIL','invalid_rows':invalid_item_values})
report={'dataset':'Olist Brazilian E-Commerce','checks':checks,'tables':table_results,'notes':['customer_unique_id repeats by design and is not a row key.','review_id repeats; review_id plus order_id is checked as the row identifier for this source version.','Blank optional order, product, and review fields are retained.','Geolocation ZIP prefixes repeat by design.']}
PROFILE.mkdir(parents=True,exist_ok=True)
(PROFILE/'olist_validation_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
for c in checks: print(f"{c['status']}: {c['check']} — {c}")
print('Report:',PROFILE/'olist_validation_report.json')
if any(c['status']=='FAIL' for c in checks): raise SystemExit(1)
