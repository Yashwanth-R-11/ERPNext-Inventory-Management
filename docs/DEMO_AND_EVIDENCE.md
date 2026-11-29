# Presentation and evidence
Use a light ERPNext theme and zoom around 90-100%. Capture the real application, visible document ID/status, relevant amounts, source links and EBS Team field. Do not substitute conceptual mockups for screenshots.

Save one image with each exact filename:
| PNG filename | Evidence and caption |
|---|---|
| 01_masters.png | Item or Customer list, plus EBS Team field on one record; explain six master types |
| 02_purchase_order.png | Submitted first PO: supplier, item, 20 units at INR 350 |
| 03_purchase_receipt.png | Receipt linked to first PO: stock increased by 20 |
| 04_purchase_invoice.png | Supplier invoice linked to receipt: payable INR 7,000 |
| 05_supplier_payment.png | Pay entry allocated INR 7,000; supplier invoice settled |
| 06_sales_order.png | Submitted first SO: 8 wireless mice at INR 599 |
| 07_delivery_note.png | Delivery linked to SO: stock falls from 20 to 12 |
| 08_sales_invoice.png | Customer invoice linked to delivery: revenue INR 4,792 |
| 09_customer_payment.png | Receive entry INR 4,792; first customer invoice settled |
| 10_sales_register.png | Actual Sales Register with company/date filters and total |
| 11_purchase_register.png | Actual Purchase Register with filters and total |
| 12_stock_balance.png | Actual Stock Balance with remaining units and value |
| 13_dashboard.png | Four live KPI cards and both charts |

All 13 images get their own page in the generated Part A PDF; the relational diagram has its own page too. Capture at least 10 actual screenshots, including all eight cycle stages, rather than submitting blank slots.

## Suggested 10-minute demo
0:00-1:00 business problem, company and team. 1:00-2:00 masters. 2:00-4:00 purchasing cycle 1, including ledger impact. 4:00-6:00 selling cycle 1 and outstanding on row 9. 6:00-7:30 reports and dashboard. 7:30-8:30 schema. 8:30-9:30 edit a customer and regenerate a report. 9:30-10:00 conclusions and limitations.

Assign each person a full cycle to learn even if speaking roles are split. Practice opening linked records, filtering by EBS reference, creating a draft, and explaining why receipt/delivery and invoice stages have different stock/accounting effects.

## Viva quick answers
- ERP: integrated operations using shared master data, transactions and controls.
- Master vs transaction: reusable Customer/Item versus dated Sales Invoice/Payment.
- Order vs invoice: order records a commitment; invoice records billing and accounting.
- Receipt vs invoice: receipt changes stock; invoice establishes supplier liability. Receipt can also post stock accounting under perpetual inventory.
- Why invoice Update Stock off? Receipt/delivery already handles quantity movement; avoid double counting.
- Why outstanding? Rows 9-10 are half paid; receipt of money is distinct from recognizing revenue.
- Why no tax? Classroom simplification; production Indian deployment needs appropriate tax configuration and compliance review.
- Are AI agents in ERPNext implemented here? No. Part B is an independent fictional product proposal, exactly as the assignment separates the two parts.
- Is this production ready? No: local evaluation deployment, demo credentials, no production operations design.
