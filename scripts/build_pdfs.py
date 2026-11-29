"""Build original project PDFs; missing evidence stays explicitly labelled."""
from pathlib import Path
import csv, json, html
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab
_fontdir=Path(reportlab.__file__).parent / "fonts"
pdfmetrics.registerFont(TTFont("EBSRegular", str(_fontdir/"Vera.ttf")))
pdfmetrics.registerFont(TTFont("EBSBold", str(_fontdir/"VeraBd.ttf")))
pdfmetrics.registerFontFamily("EBSRegular", normal="EBSRegular", bold="EBSBold", italic="EBSRegular", boldItalic="EBSBold")
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from PIL import Image
R=Path(__file__).resolve().parents[1]
W,H=595.28,841.89
INK='#173249';TEAL='#047C83';MUTED='#576D7D';PALE='#EAF5F4';ORANGE='#D87940'
with (R/'data/team.csv').open(encoding='utf-8-sig') as f:team=list(csv.DictReader(f))
with (R/'data/transaction_plan.csv').open() as f:plan=list(csv.DictReader(f))
pending=any('REPLACE' in t['srn'] or not t['srn'] for t in team)
short='PENDING' if pending else '-'.join(''.join(c for c in t['srn'][-3:] if c.isalnum()) for t in team)
revenue=sum(float(t['sales_qty'])*float(t['sales_rate']) for t in plan)
purchases=sum(float(t['purchase_qty'])*float(t['purchase_rate']) for t in plan)
cogs=sum(float(t['sales_qty'])*float(t['purchase_rate']) for t in plan)
receivable=sum(float(t['sales_qty'])*float(t['sales_rate'])*(1-float(t['customer_paid_fraction'])) for t in plan)
stock=purchases-cogs

def para(c,text,x,y,width=491,size=11,color=INK,leading=None):
 st=ParagraphStyle('p',fontName='EBSRegular',fontSize=size,leading=leading or size*1.45,textColor=HexColor(color))
 p=Paragraph(text,st);a,h=p.wrap(width,H);p.drawOn(c,x,y-h);return y-h

def page(c,n,title,subtitle='',brand='NOVA / EBS PROJECT'):
 c.setFillColor(white);c.rect(0,0,W,H,fill=1,stroke=0)
 c.setFillColor(HexColor(TEAL));c.rect(0,H-12,W,12,fill=1,stroke=0)
 c.setFont('EBSBold',9);c.setFillColor(HexColor(TEAL));c.drawString(48,H-43,brand)
 para(c,title,48,H-78,499,27)
 if subtitle:para(c,subtitle,48,H-151,499,10,MUTED)
 c.setStrokeColor(HexColor('#CFDEDF'));c.line(48,45,W-48,45)
 c.setFont('EBSRegular',8);c.setFillColor(HexColor(MUTED));c.drawString(48,29,'UE24CS343AB8 | Aug-Dec 2026');c.drawRightString(W-48,29,f'{n:02}')

def table(c,rows,y,widths=None):
 style=ParagraphStyle('cell',fontSize=9,leading=12,textColor=HexColor(INK))
 vals=[[Paragraph(html.escape(str(v)),style) for v in row] for row in rows]
 t=Table(vals,colWidths=widths or [491/len(rows[0])]*len(rows[0]),hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor(PALE)),('GRID',(0,0),(-1,-1),.3,HexColor('#CADDDD')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
 a,b=t.wrap(491,H);t.drawOn(c,48,y-b);return y-b

def imagebox(c,path,y=625,height=410):
 im=Image.open(path);iw,ih=im.size;ratio=min(491/iw,height/ih);ww,hh=iw*ratio,ih*ratio
 c.drawImage(ImageReader(im),48+(491-ww)/2,y-hh,width=ww,height=hh,mask='auto')
 return y-hh

def card(c,x,y,w,h,title,text):
 c.setFillColor(HexColor(PALE));c.roundRect(x,y-h,w,h,12,fill=1,stroke=0)
 para(c,title,x+18,y-18,w-36,15,TEAL)
 para(c,text,x+18,y-53,w-36,10)

def logo(c,x,y,scale=1):
 c.setStrokeColor(HexColor(TEAL));c.setLineWidth(3*scale)
 for dx,dy in [(0,24),(21,12),(21,-12),(0,-24),(-21,-12),(-21,12)]:c.line(x,y,x+dx*scale,y+dy*scale)
 c.setFillColor(HexColor(TEAL));c.circle(x,y,6*scale,fill=1,stroke=0)
 for dx,dy in [(0,24),(21,12),(21,-12),(0,-24),(-21,-12),(-21,12)]:c.circle(x+dx*scale,y+dy*scale,4*scale,fill=1,stroke=0)

# PART A
out=R/'docs'/f'EBS24CS-P01_{short}_ERPNext.pdf'
c=canvas.Canvas(str(out),pagesize=(W,H));c.setTitle('Nova Electronics Hub - ERPNext EBS Project Report')
page(c,1,'Nova Electronics Hub','An integrated purchasing and sales demonstration in ERPNext')
para(c,'PART A / IMPLEMENTATION REPORT',48,625,491,12,TEAL)
para(c,'From supplier order<br/>to customer payment.',48,578,491,31)
para(c,'A fictional Bengaluru electronics retailer connects purchasing, inventory, sales and finance through shared master data and linked documents.',48,465,470,13)
y=360
for t in team:y=para(c,html.escape(t['name']+' | '+t['srn']),48,y,491,11)-10
card(c,48,240,491,125,'Evidence status','Prepared report draft. Real application screenshots, laptop acceptance results and the faculty template must be added. Expected values below are dataset calculations, not measured runtime results.')
c.showPage()
page(c,2,'Business case & scope','Problem, objectives and boundaries')
y=640
for title,body in [('The business','Nova Electronics Hub sells office peripherals to schools, studios and service businesses. Separate purchase, stock and billing spreadsheets make it difficult to trace deliveries, supplier dues and customer collections.'),('The implementation','Use standard ERPNext purchase and sales documents to link each stage, maintain stock by warehouse and derive reports from submitted records. Ten distinct products support ten purchase and ten sales cycles.'),('Controls','Submit documents after checking quantities and rates; preserve source-document links. Use built-in cancellation/amendment for changes to posted records. Demo payments are ledger records, not real transfers.'),('Boundaries','INR, one active store, no GST or other taxes, no serial tracking, cash settlement and synthetic data. Two customer payments are half settled to illustrate receivables. The independent AI brochure in Part B is not implemented in this instance.')]:
 y=para(c,title,48,y,491,15,TEAL)-8;y=para(c,body,48,y,491,11)-25
c.showPage()
page(c,3,'ERPNext product profile','Source-backed context; installed version must also be captured locally')
y=table(c,[['Topic','Description'],['Developer','Frappe Technologies, India. Mumbai is its home base; its 2026 anniversary account also describes Pune and Mumbai offices.'],['Origin','Rushabh Mehta began the ERP effort for his family business in 2005; the company was founded in 2008.'],['Product','Open-source ERPNext on the Frappe framework. The packaged image tag is v16.55.0; record actual installed app versions from Help / About.'],['Modules','Accounting, selling, buying, stock, manufacturing, projects and related business operations. This project uses buying, selling, stock and accounts.'],['Customer example','Frappe publishes a Zerodha implementation story. This is a public customer reference, not an endorsement of this student project.'],['Deployment','Official Frappe Docker quickstart adapted for localhost. MariaDB, Redis, application workers, web frontend and scheduler run in containers.'] ],640,[115,376])
para(c,'Sources: frappe.io/story; frappe.io/welcome; frappe.io/about/rushabh-mehta; frappe.io/18; frappe.io/stories/Zerodha; github.com/frappe/erpnext; github.com/frappe/frappe_docker. Full URLs appear in SOURCES.md.',48,y-23,491,9,MUTED)
c.showPage()
page(c,4,'Data & workflow design','Reusable masters and two linked business cycles')
y=table(c,[['Master entity','Prepared count / purpose'],['Company','1 - legal/accounting context'],['Customer / Supplier','10 / 5 - commercial parties'],['Item / Warehouse','10 / 2 - stock products and storage'],['Item Group / Brand','4 / 5 - product classification'],['Customer / Supplier Group','1 project group each; inherited system roots remain'] ],640,[205,286])
y=para(c,'Procure-to-pay',48,y-25,491,16,TEAL)-10
y=para(c,'Purchase Order -> Purchase Receipt -> Purchase Invoice -> Payment Entry (Pay). Ten documents at each stage. Receipt moves stock; invoice and payment record liability and settlement.',48,y,491,11)-25
y=para(c,'Order-to-cash',48,y,491,16,TEAL)-10
y=para(c,'Sales Order -> Delivery Note -> Sales Invoice -> Payment Entry (Receive). Ten documents at each stage. Eight are fully settled; two remain half due. Delivery moves stock and invoice recognizes billing.',48,y,491,11)-25
para(c,'Identity: every project master and transaction carries the names and SRNs in EBS Team. References EBS-01-PO through EBS-10-RECEIVE identify demonstration records.',48,y,491,10)
c.showPage()
page(c,5,'Executive measures','Expected dataset totals - compare with actual ERPNext reports')
y=table(c,[['Measure','Expected value (INR unless noted)'],['Sales revenue',f'{revenue:,.2f}'],['Purchase spend',f'{purchases:,.2f}'],['Customer outstanding',f'{receivable:,.2f}'],['Submitted sales invoices','10'],['Cost of goods sold',f'{cogs:,.2f}'],['Gross profit',f'{revenue-cogs:,.2f}'],['Closing stock value',f'{stock:,.2f}'],['Closing stock units','120 (12 of each product)'],['Supplier outstanding','0.00']],640,[275,216])
y=para(c,'Dashboard: four live cards show revenue, purchase spend, customer outstanding and invoice count. Two bar charts compare revenue by customer and purchase spend by supplier.',48,y-24,491,11)-20
para(c,'Sales Register, Purchase Register and Stock Balance must be generated inside ERPNext. Revenue uses net invoice value, excluding tax. Stock valuation assumes no extra costs or stock movements. Cash = initial capital - supplier payments + customer collections.',48,y,491,11)
c.showPage()
page(c,6,'Relational schema','Generated with Graphviz from the editable schema.dot model')
y=imagebox(c,R/'docs/SCHEMA.png',640,440)
para(c,'Figure 1. Selected ERPNext header, child-table and payment relationships. Child rows retain links back to order/receipt/delivery rows. Payment references dynamically identify invoice DocTypes and document names.',48,y-20,491,10)
para(c,'This is a conceptual subset, not a database dump from an installed instance. Frappe Link fields are application-managed; the arrows do not assert physical SQL foreign-key constraints. schema.sql includes read-only inspection queries for checking actual tables.',48,135,491,9,MUTED)
c.showPage()
evidence=[('01_masters.png','Master data & team identity','Show realistic item/customer records and the EBS Team field. Explain six populated master entities.'),('02_purchase_order.png','Purchasing / 1. Order','First PO: 20 wireless mice at INR 350 = INR 7,000. Show supplier, submitted status and item details.'),('03_purchase_receipt.png','Purchasing / 2. Receipt','Show the receipt linked to the PO and Nova Main Store receiving 20 units.'),('04_purchase_invoice.png','Purchasing / 3. Invoice','Show the INR 7,000 supplier invoice linked to the receipt, without a second stock update.'),('05_supplier_payment.png','Purchasing / 4. Payment','Show INR 7,000 allocated to the invoice and supplier outstanding reduced to zero.'),('06_sales_order.png','Selling / 1. Order','First SO: eight wireless mice at INR 599 = INR 4,792. Show customer and submitted status.'),('07_delivery_note.png','Selling / 2. Delivery','Show the delivery linked to the sales order and warehouse balance reduced to 12 units.'),('08_sales_invoice.png','Selling / 3. Invoice','Show INR 4,792 billed from the delivery, with Update Stock disabled.'),('09_customer_payment.png','Selling / 4. Collection','Show INR 4,792 received and allocated to the first invoice. Explain the distinction between revenue and collection.'),('10_sales_register.png','Report / Sales Register','Show submitted sales invoices, company and date filters, and report totals.'),('11_purchase_register.png','Report / Purchase Register','Show supplier invoices and reconcile their net total to expected purchase spend.'),('12_stock_balance.png','Report / Stock Balance','Show opening, incoming, outgoing and balance quantities for the project warehouse.'),('13_dashboard.png','Executive dashboard','Show all four live KPI cards and both comparison charts; refresh before capturing.')]
for idx,(file,title,desc) in enumerate(evidence,7):
 page(c,idx,title,'Actual installation evidence - one image per page')
 path=R/'screenshots'/file
 if path.exists():
  try:y=imagebox(c,path,630,425)
  except Exception as e:raise RuntimeError(f'Invalid screenshot {file}') from e
 else:
  c.setFillColor(HexColor('#F4F8FA'));c.roundRect(48,235,491,395,10,fill=1,stroke=0)
  para(c,'SCREENSHOT REQUIRED',78,455,431,20,TEAL)
  para(c,'Capture your running ERPNext instance and save:<br/><b>screenshots/'+file+'</b><br/><br/>This page is an evidence placeholder, not an application screenshot.',78,407,431,12,MUTED)
  y=235
 para(c,f'<b>Figure {idx-5}.</b> '+desc,48,y-25,491,11)
 c.showPage()
page(c,20,'Validation & submission','Complete these checks on the laptop before presenting')
y=640
for body in ['Run VERIFY-DEMO. It checks submitted counts, invoice totals, outstanding amounts, remaining stock and stock-ledger presence. Store outputs/verification.json and transaction_manifest.json with the project.','Confirm both four-stage cycles can be opened through their document links. Inspect real ledger reports rather than relying only on counts. Refresh dashboard charts and regenerate reports with consistent company/date filters.','Enter every member name/SRN; add real evidence images; apply the faculty report template. Rebuild these PDFs and verify that no PENDING values or screenshot slots remain.','During evaluation, edit a master and regenerate a report. Do not mutate submitted seed transactions immediately before evidence capture. Back up the instance using BACKUP.cmd.','Preparation limitation: Docker was unavailable in the authoring environment. Static checks are recorded in outputs/package_validation.json; they do not establish runtime success. No performance or acceptance results have been invented.']:
 y=para(c,body,48,y,491,11)-25
c.showPage()
page(c,21,'References','Primary sources and original work attribution')
y=640
sources=[('Deployment and source','https://github.com/frappe/frappe_docker','https://github.com/frappe/erpnext'),('Product history and founder','https://frappe.io/story','https://frappe.io/welcome','https://frappe.io/about/rushabh-mehta'),('Locations and public customer story','https://frappe.io/18','https://frappe.io/stories/Zerodha'),('Configuration and installation','https://docs.frappe.io/erpnext/data-import','https://docs.frappe.io/framework/user/en/desk/workspace/blocks','https://docs.docker.com/desktop/setup/install/windows-install/')]
for entry in sources:
 y=para(c,entry[0],48,y,491,13,TEAL)-8
 for u in entry[1:]:y=para(c,f'<link href="{u}" color="#047C83">{u}</link>',48,y,491,9)-8
 y-=18
para(c,'Assignment: supplied EBS group project PDF, Aug-Dec 2026. Scenario, synthetic dataset, text and vector diagrams are prepared for this project. Source material was consulted on 17 November 2026 (India time). Adapt and explain the work yourself; follow faculty rules on assistance and originality.',48,y,491,10)
c.save()

# PART B: 6-page original fictional brochure
out=R/'docs'/f'EBS24CS-P02_{short}_AsterFlow.pdf'
c=canvas.Canvas(str(out),pagesize=(W,H));c.setTitle('AsterFlow - Agentic operations, accountable decisions')
page(c,1,'AsterFlow','Agentic operations. Accountable decisions.','ASTERFLOW / PRODUCT CONCEPT')
logo(c,294,512,3)
para(c,'Your next operating team.<br/>Built into your business system.',48,367,491,29)
para(c,'An AI-native EBS concept for growing distributors: agents investigate exceptions, prepare the next action and keep people in control of business commitments.',48,268,491,13)
para(c,'SALES  /  PROCUREMENT  /  INVENTORY  /  FINANCE',48,155,491,10,TEAL)
para(c,'Fictional student sales brochure. Proposed capabilities, illustrative pricing and non-operational contacts. Separate from the ERPNext implementation.',48,109,491,9,MUTED)
c.showPage()
page(c,2,'One connected operation','A shared record from demand to collection.','ASTERFLOW / THE OFFERING')
for x,y,t,b in [(48,635,'Sales','Quotes, orders, customer commitments and collection follow-up in one customer history.'),(303,635,'Procurement','Supplier comparison, approval queues, purchase orders and receipt matching.'),(48,475,'Inventory & warehouse','Stock availability, replenishment recommendations, transfers and exception queues.'),(303,475,'Finance','Invoice capture, reconciliation suggestions, cash visibility and audited approvals.')]:card(c,x,y,244,142,t,b)
para(c,'Implementation that stays with you',48,278,491,20,TEAL)
para(c,'Discover your processes -> clean and migrate data -> configure controls -> train each role -> launch with support. Optional extensions cover production, quality checks and people operations.',48,230,491,12)
para(c,'Services: implementation workshops, role-based training, migration validation and support. Every rollout begins with a measurable baseline; no savings or accuracy outcomes are promised without a pilot.',48,151,491,10,MUTED)
c.showPage()
page(c,3,'Meet your operational agents','Reason, plan, propose - act only within assigned authority.','ASTERFLOW / THREE AGENTS')
card(c,48,640,491,145,'01  Procurement planner','Trigger: projected stock falls below reorder level.<br/>Reason: compare lead time, available stock and approved supplier terms.<br/>Action: draft a purchase order with a rationale and evidence links.<br/><b>Human gate:</b> buyer approves quantity, supplier and commitment.')
card(c,48,475,491,145,'02  Sales commitment agent','Trigger: a new order cannot be fully supplied.<br/>Reason: assess inventory, incoming receipts and delivery promises.<br/>Action: propose a split delivery and draft customer communication.<br/><b>Human gate:</b> sales lead approves revised dates and any discount.')
card(c,48,310,491,145,'03  Finance exception analyst','Trigger: an invoice arrives or a matching discrepancy appears.<br/>Reason: compare order, receipt, price and supplier history.<br/>Action: explain differences and route exceptions to the right reviewer.<br/><b>Human gate:</b> finance approves posting; payments need separate release.')
para(c,'Agents do not invent missing evidence. Low-confidence cases stop for review. Each recommendation records inputs, rationale, reviewer and resulting transaction.',48,128,491,10,MUTED)
c.showPage()
page(c,4,'From low stock to restock','A proposed procurement flow with explicit human checkpoints.','ASTERFLOW / HOW IT WORKS')
steps=[('AI','Detect shortage','Compare demand and available stock.'),('AI','Prepare purchase draft','Check approved suppliers, pricing and lead time.'),('HUMAN','Approve commitment','Buyer reviews evidence, limits and exceptions.'),('SYSTEM','Issue approved order','Execute exactly the approved version; log its ID.'),('HUMAN + AI','Receive and reconcile','Warehouse confirms receipt; AI compares the invoice.')]
y=640
for i,(owner,title,body) in enumerate(steps):
 c.setFillColor(HexColor(PALE if owner=='AI' else '#F7EFE5'));c.roundRect(48,y-80,491,80,9,fill=1,stroke=0)
 para(c,owner,62,y-15,105,9,TEAL);para(c,title,177,y-13,342,14);para(c,body,177,y-40,342,10,MUTED)
 if i<len(steps)-1:
  c.setStrokeColor(HexColor(TEAL));c.setLineWidth(1.5);c.line(294,y-83,294,y-98);c.line(294,y-98,290,y-93);c.line(294,y-98,298,y-93)
 y-=106
para(c,'Exception path: a mismatch, changed price or missing approval pauses execution and returns the case to a reviewer. A final finance approval is required before posting or releasing a payment.',48,105,491,10,MUTED)
c.showPage()
page(c,5,'Trust is part of the workflow','Proposed controls that make agent actions inspectable.','ASTERFLOW / TRUST & SECURITY')
y=640
for t,b in [('Least privilege','Each agent receives only the document access and allowed actions needed for its role. Separate maker and approver permissions prevent self-approval.'),('Evidence before execution','Show source records, proposed field changes and approval scope. Treat supplier emails and attachments as untrusted content; they cannot change system permissions.'),('Data protection','Proposed tenant isolation, encryption in transit and at rest, configurable retention and access logs. Sensitive fields are masked before model processing where practical.'),('Audit and recovery','Keep immutable action histories, document versions and approval records. Use idempotent execution keys to reduce duplicate orders. A kill switch stops new agent actions; authorized users handle reversals.'),('Honest assurance','No security certifications, guaranteed model accuracy or compliance approvals are claimed. Validate permissions, model behavior and recovery in a controlled pilot before rollout.')]:
 y=para(c,t,48,y,491,16,TEAL)-9;y=para(c,b,48,y,491,11)-26
c.showPage()
page(c,6,'Start with one process','Illustrative packages - fictional pricing, not a commercial offer.','ASTERFLOW / PLANS & PEOPLE')
y=table(c,[['Plan','Illustrative price','Scope'],['Launch','INR 4,999 / month','5 users; sales, inventory; agent drafts only'],['Operate','INR 14,999 / month','20 users; three agent modules; approval controls'],['Transform','Custom quote','Process design, migration and dedicated enablement']],640,[105,140,246])
y=para(c,'Illustrative prices exclude tax, implementation, third-party services and model usage. Limits and service levels would be agreed before any real contract.',48,y-16,491,9,MUTED)-28
y=para(c,'Your student leadership team',48,y,491,18,TEAL)-12
for t in team:
 name=html.escape(t['name']);role=html.escape(t.get('role') or 'Company Officer');srn=html.escape(t['srn'])
 y=para(c,f'<b>{name}</b> - {role}<br/>{srn}',48,y,491,10)-13
y=para(c,'Book a fictional discovery session',48,y-5,491,16,TEAL)-8
y=para(c,'hello@asterflow.example | https://asterflow.example<br/>Bengaluru, India (fictional office)',48,y,491,10)-15
para(c,'Original student concept, copy and vector illustrations. Conceptual reference: https://docs.frappe.io/erpnext (business processes). No affiliation with Frappe; AI capabilities described here are proposals. The .example contacts do not accept inquiries.',48,min(y,135),491,8,MUTED)
c.save()
print('Built both PDFs; team details pending:',pending)
