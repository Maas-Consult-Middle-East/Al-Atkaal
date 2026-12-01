from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from frappe.custom.doctype.property_setter.property_setter import make_property_setter


def setup_custom_fields():
	fields = {
		"Quotation": [{
			"fieldname": "custom_sales_person",
			"label": "Sales Person",
			"fieldtype": "Link",
			"options": "Sales Person",
			"insert_after": "customer_name",
			"allow_on_submit": 1,
			"description": "Salesperson responsible for this quotation, used in the Win Loss Report.",
		}]
	}
	# The native document mapper carries matching field names through conversions.
	for doctype, insert_after in (
		("Lead", "request_type"),
		("Opportunity", "opportunity_type"),
		("Quotation", "order_type"),
	):
		fields.setdefault(doctype, []).append({
			"fieldname": "custom_service_and_business_type",
			"label": "Types of Services and Business",
			"fieldtype": "Select",
			"options": "\nServices\nTrading\nManpower Service\nMaintenance Contract",
			"insert_after": insert_after,
		})
		fields[doctype].append({
			"fieldname": "custom_customer_opportunity_status",
			"label": "Customer Opportunity Status",
			"fieldtype": "Select",
			"options": "\nBidding\nIn Hand",
			"insert_after": "custom_service_and_business_type",
		})
	create_custom_fields(fields)
	create_custom_fields({"Lead": [
		{"fieldname": "custom_contact_person", "label": "Contact Person", "fieldtype": "Link",
		 "options": "Contact", "insert_after": "customer", "depends_on": "customer",
		 "description": "Select the person for this enquiry. Create each person as a separate Contact linked to the same Customer."},
		{"fieldname": "custom_contact_name", "label": "Contact Name", "fieldtype": "Data",
		 "insert_after": "custom_contact_person", "fetch_from": "custom_contact_person.full_name", "read_only": 1},
		{"fieldname": "custom_contact_email", "label": "Contact Email", "fieldtype": "Data",
		 "insert_after": "custom_contact_name", "fetch_from": "custom_contact_person.email_id", "read_only": 1},
		{"fieldname": "custom_contact_mobile", "label": "Contact Mobile", "fieldtype": "Data",
		 "insert_after": "custom_contact_email", "fetch_from": "custom_contact_person.mobile_no", "read_only": 1},
	]})
	make_property_setter("Lead", "customer", "depends_on", "", "Data")
