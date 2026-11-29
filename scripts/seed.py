"""Optional local evaluation-data loader; run inside bench, after setup wizard.
Uses standard ERPNext documents/mappers; no custom app or altered business logic.
Run only on the dedicated fresh demo site. See docs/MANUAL_WORKFLOWS.md.
"""
import csv, json
from pathlib import Path
import frappe
from frappe.utils import add_days, flt
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
from erpnext.stock.doctype.purchase_receipt.purchase_receipt import make_purchase_invoice
from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
from erpnext.stock.doctype.delivery_note.delivery_note import make_sales_invoice
from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

ROOT = Path('/home/frappe/frappe-bench/ebs_project')
CFG = json.loads((ROOT/'project.json').read_text())
COMPANY=CFG['company']
def rows(file):
    with (ROOT/'data'/file).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
TEAM_ROWS=rows('team.csv')
if not 1 <= len(TEAM_ROWS) <= 4 or any(not r['name'].strip() or not r['srn'].strip() or 'REPLACE' in r['srn'] for r in TEAM_ROWS):
    raise RuntimeError('Edit data/team.csv with every team member name and SRN (1 to 4 members), then rerun.')
TEAM=' | '.join(r['name']+' ('+r['srn']+')' for r in TEAM_ROWS)
if not frappe.db.exists('Company', COMPANY):
    raise RuntimeError('Finish the browser setup wizard first: company Nova Electronics Hub, abbreviation NEH, country India, currency INR.')
if frappe.db.get_value('Company', COMPANY, 'abbr') != CFG['abbr']:
    raise RuntimeError('Company abbreviation must be NEH. Use a fresh dedicated site or update project.json consistently.')
if frappe.db.get_value('Company', COMPANY, 'default_currency') != 'INR':
    raise RuntimeError('Demo calculations require company currency INR.')
frappe.set_user('Administrator')
MASTER=['Company','Customer','Supplier','Item','Warehouse','Item Group','Brand','Customer Group','Supplier Group']
TRANS=['Purchase Order','Purchase Receipt','Purchase Invoice','Sales Order','Delivery Note','Sales Invoice','Payment Entry','Journal Entry']
fields={d:[dict(fieldname='custom_ebs_team',label='EBS Team - Names and SRNs',fieldtype='Small Text',insert_after='title' if frappe.get_meta(d).has_field('title') else None)] for d in MASTER+TRANS}
for d in TRANS:
    fields[d].append(dict(fieldname='custom_ebs_ref',label='EBS Demo Reference',fieldtype='Data',unique=1,no_copy=1))
create_custom_fields(fields,update=True)
frappe.db.commit()

def ensure(dt, key, data):
    found=frappe.db.exists(dt,key)
    if found:
        doc=frappe.get_doc(dt,found)
    else:
        doc=frappe.get_doc(dict(doctype=dt,**data))
        doc.insert()
    if frappe.get_meta(dt).has_field('custom_ebs_team'):
        doc.db_set('custom_ebs_team',TEAM,update_modified=False)
    return doc

def transaction(dt, ref, factory, date):
    found=frappe.db.get_value(dt,{'custom_ebs_ref':ref},'name')
    if found:
        doc=frappe.get_doc(dt,found)
        if doc.docstatus != 1:
            raise RuntimeError(f'{dt} {found} is draft/cancelled. Resolve it before rerunning; no duplicates will be created.')
        doc.db_set('custom_ebs_team',TEAM,update_modified=False)
        return doc
    doc=factory()
    doc.custom_ebs_ref=ref;doc.custom_ebs_team=TEAM
    if doc.meta.has_field('posting_date'):
        doc.set_posting_time=1;doc.posting_date=date
        doc.posting_time='10:00:00' if dt in ['Purchase Receipt','Purchase Invoice'] else '12:00:00'
    if doc.meta.has_field('transaction_date'): doc.transaction_date=date
    if dt in ['Purchase Invoice','Sales Invoice']:
        doc.due_date=add_days(date,7)
        doc.set('payment_schedule',[])
    doc.insert();doc.submit()
    return doc

ensure('Company',COMPANY,{})
ensure('Customer Group','Commercial',dict(customer_group_name='Commercial',parent_customer_group='All Customer Groups'))
ensure('Supplier Group','Distributor',dict(supplier_group_name='Distributor',parent_supplier_group='All Supplier Groups'))
ensure('Territory','India',dict(territory_name='India',parent_territory='All Territories'))
ensure('UOM','Nos',dict(uom_name='Nos',must_be_whole_number=1))
for r in rows('item_groups.csv'):ensure('Item Group',r['item_group_name'],r)
for r in rows('brands.csv'):ensure('Brand',r['brand'],r)
for r in rows('warehouses.csv'):ensure('Warehouse',r['warehouse_name']+' - '+CFG['abbr'],r)
WH='Nova Main Store - '+CFG['abbr']
for r in rows('customers.csv'):ensure('Customer',{'customer_name':r['customer_name']},r)
for r in rows('suppliers.csv'):ensure('Supplier',{'supplier_name':r['supplier_name']},r)
for r in rows('items.csv'):
    data={k:v for k,v in r.items() if k not in ['purchase_rate','sales_rate']}
    data.update(is_stock_item=1,valuation_rate=0,item_defaults=[dict(company=COMPANY,default_warehouse=WH)])
    ensure('Item',r['item_code'],data)
frappe.db.commit()
CASH=frappe.db.get_value('Account',dict(company=COMPANY,account_type='Cash',is_group=0),'name')
EQUITY=frappe.db.get_value('Account',dict(company=COMPANY,account_name='Shareholders Funds',is_group=0),'name')
if not CASH or not EQUITY:raise RuntimeError('Company chart of accounts needs a Cash ledger and an Equity ledger.')
transaction('Journal Entry','EBS-CAPITAL',lambda:frappe.get_doc(dict(doctype='Journal Entry',company=COMPANY,voucher_type='Journal Entry',user_remark='Fictional proprietor funding for classroom demonstration',accounts=[dict(account=CASH,debit_in_account_currency=CFG['opening_cash']),dict(account=EQUITY,credit_in_account_currency=CFG['opening_cash'])])),CFG['start_date'])
frappe.db.commit()

def order(dt,party,item,qty,rate,date):
    key='supplier' if dt=='Purchase Order' else 'customer'
    party_dt='Supplier' if key=='supplier' else 'Customer'
    party_key='supplier_name' if key=='supplier' else 'customer_name'
    name=frappe.db.get_value(party_dt,{party_key:party},'name')
    values=dict(doctype=dt,company=COMPANY,currency='INR',conversion_rate=1,transaction_date=date,schedule_date=date,delivery_date=date,set_warehouse=WH,items=[dict(item_code=item,qty=qty,rate=rate,warehouse=WH,schedule_date=date,delivery_date=date)],taxes=[])
    values[key]=name
    if dt=='Sales Order':values['order_type']='Sales'
    return frappe.get_doc(values)

def payment(invoice,date,fraction=1):
    pe=get_payment_entry(invoice.doctype,invoice.name,bank_account=CASH)
    pe.posting_date=date;pe.reference_date=date
    pe.reference_no='EBS-'+invoice.name
    if fraction != 1:
        amount=round(flt(invoice.grand_total)*fraction,2)
        pe.paid_amount=amount;pe.received_amount=amount
        for row in pe.references:row.allocated_amount=amount
        pe.set_amounts()
    return pe

manifest=[]
try:
    for r in rows('transaction_plan.csv'):
        i=int(r['cycle']);d=r['date'];ref=f'EBS-{i:02}'
        po=transaction('Purchase Order',ref+'-PO',lambda:order('Purchase Order',r['supplier'],r['item_code'],int(r['purchase_qty']),float(r['purchase_rate']),d),d)
        pr=transaction('Purchase Receipt',ref+'-PR',lambda:make_purchase_receipt(po.name),d)
        pi=transaction('Purchase Invoice',ref+'-PI',lambda:make_purchase_invoice(pr.name),d)
        pay=transaction('Payment Entry',ref+'-PAY',lambda:payment(pi,d),d)
        so=transaction('Sales Order',ref+'-SO',lambda:order('Sales Order',r['customer'],r['item_code'],int(r['sales_qty']),float(r['sales_rate']),d),d)
        dn=transaction('Delivery Note',ref+'-DN',lambda:make_delivery_note(so.name),d)
        si=transaction('Sales Invoice',ref+'-SI',lambda:make_sales_invoice(dn.name),d)
        receive=transaction('Payment Entry',ref+'-RECEIVE',lambda:payment(si,d,float(r['customer_paid_fraction'])),d)
        manifest.append({'cycle':i,**{k:v.name for k,v in [('po',po),('pr',pr),('pi',pi),('pay',pay),('so',so),('dn',dn),('si',si),('receive',receive)]}})
        frappe.db.commit()
        print('Completed cycle',i,flush=True)
except Exception:
    frappe.db.rollback()
    print('Current cycle rolled back. Earlier completed cycles remain. Correct the error and rerun.',flush=True)
    raise

filters=lambda dt:json.dumps([[dt,'company','=',COMPANY],[dt,'docstatus','=',1],[dt,'custom_ebs_ref','like','EBS-%']])
cards=[]
for label,dt,fn,field in [('EBS Sales Revenue','Sales Invoice','Sum','base_net_total'),('EBS Purchase Spend','Purchase Invoice','Sum','base_net_total'),('EBS Customer Outstanding','Sales Invoice','Sum','outstanding_amount'),('EBS Sales Invoice Count','Sales Invoice','Count',None)]:
    values=dict(label=label,type='Document Type',document_type=dt,function=fn,filters_json=filters(dt),is_public=1,is_standard=0,show_percentage_stats=0)
    if field:values['aggregate_function_based_on']=field
    card=ensure('Number Card',label,values);cards.append(dict(card=card.name))
charts=[]
for title,dt,group in [('EBS Revenue by Customer','Sales Invoice','customer'),('EBS Spend by Supplier','Purchase Invoice','supplier')]:
    chart=ensure('Dashboard Chart',title,dict(chart_name=title,chart_type='Group By',document_type=dt,group_by_based_on=group,group_by_type='Sum',aggregate_function_based_on='base_net_total',number_of_groups=10,type='Bar',filters_json=filters(dt),is_public=1,is_standard=0,timeseries=0))
    charts.append(dict(chart=chart.name,width='Full'))
ensure('Dashboard','EBS Executive Overview',dict(dashboard_name='EBS Executive Overview',cards=cards,charts=charts,is_standard=0))
frappe.db.commit()
(ROOT/'outputs'/'transaction_manifest.json').write_text(json.dumps(manifest,indent=2))
print('SUCCESS: 10 purchasing and 10 selling cycles. Search Dashboard -> EBS Executive Overview.')
print('Run VERIFY-DEMO next. Copy outputs from the container with the supplied script.')
