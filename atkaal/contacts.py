import frappe
from frappe import _
from frappe.contacts.doctype.contact.contact import get_contact_details
from erpnext.crm.doctype.lead import lead as standard_lead


def selected_contact(lead):
	if not lead.get("custom_contact_person"):
		return None
	if not lead.customer:
		frappe.throw(_("Select a Customer before selecting a Contact Person."))
	frappe.get_doc("Customer", lead.customer).check_permission("read")
	contact = frappe.get_doc("Contact", lead.custom_contact_person)
	contact.check_permission("read")
	if not any(link.link_doctype == "Customer" and link.link_name == lead.customer for link in contact.links):
		frappe.throw(_("Contact Person must be linked to the selected Customer."))
	return get_contact_details(contact.name)


class LeadContactMixin:
	def before_insert(self):
		if self.get("custom_contact_person"):
			selected_contact(self)
			# Reuse the explicitly selected Customer contact; do not auto-create another person.
			self.contact_doc = None
		else:
			super().before_insert()

	def validate(self):
		details = selected_contact(self) or {}
		for target, source in (("custom_contact_name", "contact_display"),
			("custom_contact_email", "contact_email"), ("custom_contact_mobile", "contact_mobile")):
			self.set(target, details.get(source))
		super().validate()


def apply_customer_contact(source_name, target):
	lead = frappe.get_doc("Lead", source_name)
	lead.check_permission("read")
	details = selected_contact(lead)
	if not details:
		return target
	party_field = "opportunity_from" if target.doctype == "Opportunity" else "quotation_to"
	target.set(party_field, "Customer")
	target.party_name = lead.customer
	target.customer_name = frappe.get_cached_value("Customer", lead.customer, "customer_name")
	# Lead addresses may not belong to this existing Customer. Let native defaults choose its address.
	target.customer_address = None
	target.address_display = None
	target.update(details)
	if target.doctype == "Quotation":
		target.run_method("set_missing_values")
	return target


@frappe.whitelist()
def make_opportunity(source_name, target_doc=None):
	return apply_customer_contact(source_name, standard_lead.make_opportunity(source_name, target_doc))


@frappe.whitelist()
def make_quotation(source_name, target_doc=None):
	return apply_customer_contact(source_name, standard_lead.make_quotation(source_name, target_doc))
