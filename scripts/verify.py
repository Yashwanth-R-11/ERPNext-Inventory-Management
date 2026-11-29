"""Read-only acceptance checks against the seeded ERPNext database."""
import json,csv
from pathlib import Path
import frappe
from frappe.utils import flt
ROOT=Path('/home/frappe/frappe-bench/ebs_project')
with (ROOT/'data/transaction_plan.csv').open() as f:plan=list(csv.DictReader(f))
expected_sales=sum(float(r['sales_qty'])*float(r['sales_rate']) for r in plan)
expected_purchase=sum(float(r['purchase_qty'])*float(r['purchase_rate']) for r in plan)
expected_due=sum(float(r['sales_qty'])*float(r['sales_rate'])*(1-float(r['customer_paid_fraction'])) for r in plan)
checks=[]
def check(label,actual,expected):
    ok=abs(actual-expected)<0.02
    checks.append(dict(check=label,actual=actual,expected=expected,passed=ok))
for dt in ['Purchase Order','Purchase Receipt','Purchase Invoice','Sales Order','Delivery Note','Sales Invoice','Payment Entry']:
    check(dt+' submitted count',frappe.db.count(dt,{'custom_ebs_ref':['like','EBS-%'],'docstatus':1}),20 if dt=='Payment Entry' else 10)
for dt,field,expected in [('Sales Invoice','base_net_total',expected_sales),('Purchase Invoice','base_net_total',expected_purchase),('Sales Invoice','outstanding_amount',expected_due),('Purchase Invoice','outstanding_amount',0)]:
    values=frappe.get_all(dt,filters={'custom_ebs_ref':['like','EBS-%'],'docstatus':1},fields=[field])
    check(dt+' '+field,sum(flt(v[field]) for v in values),expected)
for r in plan:
    qty=frappe.db.get_value('Bin',{'item_code':r['item_code'],'warehouse':'Nova Main Store - NEH'},'actual_qty') or 0
    check(r['item_code']+' stock',flt(qty),int(r['purchase_qty'])-int(r['sales_qty']))
for dt in ['Purchase Receipt','Delivery Note']:
    docs=frappe.get_all(dt,filters={'custom_ebs_ref':['like','EBS-%'],'docstatus':1},fields=['name'])
    for d in docs:
        check(dt+' '+d.name+' stock ledger present',int(bool(frappe.db.exists('Stock Ledger Entry',{'voucher_no':d.name,'voucher_type':dt,'is_cancelled':0}))),1)

for dt, child_link in [('Purchase Receipt','purchase_order'),('Purchase Invoice','purchase_receipt'),('Delivery Note','against_sales_order'),('Sales Invoice','delivery_note')]:
    for record in frappe.get_all(dt,filters={'custom_ebs_ref':['like','EBS-%'],'docstatus':1},pluck='name'):
        doc=frappe.get_doc(dt,record)
        check(record+' source links',int(bool(doc.items) and all(row.get(child_link) for row in doc.items)),1)
        check(record+' team identity',int(bool(doc.custom_ebs_team)),1)
entries=frappe.get_all('GL Entry',filters={'company':'Nova Electronics Hub','is_cancelled':0},fields=['debit','credit'])
check('Company GL debit-credit balance',sum(flt(x.debit)-flt(x.credit) for x in entries),0)
dash=frappe.get_doc('Dashboard','EBS Executive Overview')
check('Dashboard cards',len(dash.cards),4)
check('Dashboard charts',len(dash.charts),2)
result={'passed':all(c['passed'] for c in checks),'checks':checks}
(ROOT/'outputs/verification.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if not result['passed']:raise RuntimeError('Verification failed. Review outputs/verification.json before presentation.')
