-- EXPLANATORY MODEL ONLY. Do not execute against ERPNext.
-- Actual MariaDB table names use the `tab` prefix, e.g. `tabSales Invoice`.
-- Frappe's Link and Dynamic Link relationships are application-managed,
-- not a claim that every link is a physical SQL FOREIGN KEY constraint.
-- Child tables have name, parent, parenttype, parentfield and idx.
-- See schema.dot / SCHEMA.png for selected actual DocTypes and source links.
-- Read-only inspection in a bench database console:
SHOW TABLES LIKE 'tab%';
SHOW COLUMNS FROM `tabSales Invoice`;
SHOW COLUMNS FROM `tabSales Invoice Item`;
SHOW COLUMNS FROM `tabPurchase Invoice Item`;
SHOW COLUMNS FROM `tabPayment Entry Reference`;
-- Report: trace invoiced goods to delivery and order without changing data.
SELECT si.name AS invoice, si.customer, sii.item_code,
       sii.delivery_note, dni.against_sales_order, sii.qty, sii.amount
FROM `tabSales Invoice` si
JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
LEFT JOIN `tabDelivery Note Item` dni ON dni.name = sii.dn_detail
WHERE si.docstatus = 1 AND si.custom_ebs_ref LIKE 'EBS-%';
