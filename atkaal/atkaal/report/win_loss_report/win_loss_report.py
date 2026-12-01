import frappe
from frappe import _
from frappe.utils import getdate


def execute(filters=None):
	filters = frappe._dict(filters or {})
	group_by = filters.get("group_by") or "Salesperson"
	if group_by not in ("Salesperson", "Customer"):
		frappe.throw(_("Invalid Group By"))
	if filters.from_date and filters.to_date and getdate(filters.from_date) > getdate(filters.to_date):
		frappe.throw(_("From Date cannot be after To Date"))

	conditions = [
		["docstatus", "=", 1],
		["status", "in", ["Ordered", "Partially Ordered", "Lost"]],
	]
	for field, operator, value in (
		("company", "=", filters.company),
		("transaction_date", ">=", filters.from_date),
		("transaction_date", "<=", filters.to_date),
		("custom_sales_person", "=", filters.sales_person),
		("party_name", "=", filters.customer),
	):
		if value:
			conditions.append([field, operator, value])
	if group_by == "Customer" or filters.customer:
		conditions.append(["quotation_to", "=", "Customer"])

	# Apply document and user permissions before aggregating; no item joins to inflate counts.
	quotations = frappe.get_list(
		"Quotation", filters=conditions,
		fields=["name", "status", "custom_sales_person", "party_name", "customer_name"],
		limit_page_length=0,
	)
	groups = {}
	for quotation in quotations:
		key = quotation.custom_sales_person if group_by == "Salesperson" else quotation.party_name
		row = groups.setdefault(key or "", {
			"party": key,
			"party_name": (key or _("Not Assigned")) if group_by == "Salesperson" else quotation.customer_name,
			"won": 0, "lost": 0,
		})
		row["lost" if quotation.status == "Lost" else "won"] += 1

	columns = [
		{"fieldname": "party", "label": _("Sales Person") if group_by == "Salesperson" else _("Customer"),
		 "fieldtype": "Link", "options": "Sales Person" if group_by == "Salesperson" else "Customer", "width": 220},
		{"fieldname": "party_name", "label": _("Name"), "fieldtype": "Data", "width": 240},
		{"fieldname": "won", "label": _("Quotations Won"), "fieldtype": "Int", "width": 160},
		{"fieldname": "lost", "label": _("Quotations Lost"), "fieldtype": "Int", "width": 160},
	]
	message = _("Won: Ordered or Partially Ordered. Lost: marked Lost. Dates refer to quotation date. Customer grouping includes only quotations addressed to customers.")
	return columns, sorted(groups.values(), key=lambda row: row["party"] or ""), message
