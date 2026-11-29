# No-code configuration and demonstration guide
Use this route if scripted preparation is not allowed. Never combine manual entry and the loader on the same dataset unless you use the exact EBS references: duplicates distort totals. Work in the standard ERPNext interface; use search to find each named DocType/report.

## 1. Company and identities
Complete the setup wizard as in README-FIRST.md. Use Customize Form to add a Small Text field labelled `EBS Team - Names and SRNs` (fieldname `custom_ebs_team`) to Company, Customer, Supplier, Item, Warehouse, Item Group, Brand, Customer Group, Supplier Group, Purchase Order, Purchase Receipt, Purchase Invoice, Sales Order, Delivery Note, Sales Invoice, Payment Entry and Journal Entry. Add a Data field `EBS Demo Reference` (`custom_ebs_ref`) to the transaction types; mark Unique and No Copy. Save/Update, refresh. Enter ALL names and SRNs on every demo master and document before submitting. Do not add names only in the report.

## 2. Masters (at least six types)
Use New or Data Import. CSV files are source data, not guaranteed version-specific ERPNext import templates. Download a blank import template FROM YOUR INSTALLED INSTANCE, choose required fields, then copy matching columns from data/*.csv; map field names in Data Import, inspect validation, and import. Add custom_ebs_team to your import template. Purchase/sales rate columns in items.csv are planning values; don't map them to nonexistent Item fields.

Create in this order:
1. Customer Group Commercial under All Customer Groups; Supplier Group Distributor under All Supplier Groups. Territory India (reuse if present), UOM Nos (reuse).
2. Four Item Groups from item_groups.csv under All Item Groups, with Is Group unchecked; five Brands from brands.csv.
3. Two Warehouses from warehouses.csv for Nova Electronics Hub. ERPNext appends ` - NEH`.
4. Ten Customers from customers.csv and five Suppliers from suppliers.csv.
5. Ten Items from items.csv: Maintain Stock checked, UOM Nos, no serial/batch tracking. Set company default warehouse to Nova Main Store - NEH. Do not enter opening stock because purchases supply the goods.
6. Check company standard account defaults: receivable, payable, income, expenses, stock and cost center. Use the Cash ledger for demo settlements. Set accounting period to include November 2026.
7. Journal Entry on 1 November 2026: debit Cash INR 500,000, credit a leaf Equity/Capital account INR 500,000. Label EBS-CAPITAL. This is fictional owner funding, not revenue.

## 3. Procure-to-pay: repeat for each of the ten rows
Use data/transaction_plan.csv as the input sheet. Enter exact dates, quantities and rates; no tax rows or discounts. Set company Nova Electronics Hub and currency INR.
1. **Purchase Order**: supplier, transaction date, required date, item, purchase_qty, purchase_rate, warehouse Nova Main Store - NEH. Ref EBS-01-PO for row 1. Save then Submit. Screenshot the item table, total and submitted status.
2. From that submitted order choose **Create > Purchase Receipt**. Check source PO links, warehouse and quantity. Set posting date to the same row date. Ref EBS-01-PR. Save/Submit. Screenshot the received stage; inspect Stock Ledger.
3. From the receipt choose **Create > Purchase Invoice**. Keep Update Stock off (the receipt already moved stock). Ref EBS-01-PI. Posting date = row date, due date seven days later. Save/Submit. Screenshot invoice and linked receipt.
4. From invoice choose **Create > Payment** (Payment Entry). Payment Type Pay, correct supplier, company Cash ledger as paid-from account, allocated amount = full invoice, posting date = row date. Reference/date if requested; ref EBS-01-PAY. Save/Submit. Screenshot payment reference/allocation and show invoice outstanding = zero.
Repeat EBS-02 through EBS-10. Do not create invoices directly without links: linked stages are what prove the cycle.

## 4. Order-to-cash: repeat for each of the ten rows
Purchases must exist first. Use the same item/warehouse and row date; delivery posting time should be later than receipt time.
1. **Sales Order**: customer, order type Sales, item, sales_qty, sales_rate, delivery date = row date. Ref EBS-01-SO. Save/Submit. Screenshot order details.
2. **Create > Delivery Note** from submitted order. Ref EBS-01-DN. Same date, correct warehouse; Save/Submit. Screenshot and inspect stock decrease.
3. **Create > Sales Invoice** from delivery note. Update Stock off. Ref EBS-01-SI, due seven days later. Save/Submit. Screenshot linked delivery/invoice.
4. **Create > Payment** from invoice. Type Receive, Cash as paid-to, correct customer, reference/date as requested. Ref EBS-01-RECEIVE. Allocate full total for rows 1-8 and exactly 50% for rows 9-10; set paid/received amount to that allocation. Save/Submit. Screenshot allocation and outstanding.
Rows 9-10 deliberately demonstrate partial settlement. Show a fully paid row (e.g. 1) for the four-stage completed-cycle screenshots.

## 5. Reports and executive dashboard
Report date range 2026-11-01 to 2026-11-10; company Nova Electronics Hub. Run **Sales Register**, **Purchase Register**, **Stock Balance**, and optionally Accounts Receivable. Export visible reports to PDF/CSV from ERPNext and record actual totals. Include Customer list as master-data evidence.

Create four Number Cards (Type Document Type, public if needed):
| Label | Document Type | Function / field |
|---|---|---|
| EBS Sales Revenue | Sales Invoice | Sum / base_net_total |
| EBS Purchase Spend | Purchase Invoice | Sum / base_net_total |
| EBS Customer Outstanding | Sales Invoice | Sum / outstanding_amount |
| EBS Sales Invoice Count | Sales Invoice | Count |
For each: filters company = Nova Electronics Hub, docstatus = 1, custom_ebs_ref like EBS-%. Keep date scope consistent if you later add transactions.

Create two Dashboard Charts (Group By, Bar, timeseries off): Sales Invoice grouped by customer, sum base_net_total; Purchase Invoice grouped by supplier, sum base_net_total. Use the same filters and up to ten groups. Add the four cards and two charts to Dashboard `EBS Executive Overview`; save, refresh and capture the entire dashboard. If your UI presents dashboards differently, add these same Number Card and Dashboard Chart records to a new Workspace through its editor.

## 6. Live evaluation
Change the phone number on a customer master, save and reopen. Demonstrate a NEW draft order with one item and show how price x quantity determines total. Do not alter submitted seed transactions just before screenshots or verification. Explain cancel/amend when asked how posted records are corrected. Regenerate one report with date/company filters and explain its ledger/business source.
