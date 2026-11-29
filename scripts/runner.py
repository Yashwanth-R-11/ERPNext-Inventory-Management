"""Run one local project task in the ERPNext virtualenv with a site context."""
import os
import runpy
import sys
from pathlib import Path
import frappe
BENCH=Path('/home/frappe/frappe-bench')
if len(sys.argv)!=2 or sys.argv[1] not in ('seed','verify'):
    raise SystemExit('Usage: runner.py seed|verify')
os.chdir(BENCH / "sites")
frappe.init(site='frontend',sites_path=str(BENCH/'sites'))
try:
    frappe.connect()
    frappe.set_user('Administrator')
    runpy.run_path(str(BENCH/'ebs_project'/'scripts'/(sys.argv[1]+'.py')),run_name='__main__')
    frappe.db.commit()
except Exception:
    if frappe.db:frappe.db.rollback()
    raise
finally:
    frappe.destroy()
