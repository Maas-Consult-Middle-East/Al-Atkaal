import unittest

import frappe
from frappe.utils import add_days, nowdate
from atkaal.contacts import make_opportunity, make_quotation
from erpnext.crm.doctype.opportunity.opportunity import make_quotation as opportunity_quotation
from erpnext.selling.doctype.quotation.quotation import make_sales_order, make_sales_invoice
from erpnext.selling.doctype.sales_order.sales_order import make_sales_invoice as order_invoice


class TestCustomerContacts(unittest.TestCase):
	def setUp(self):
		frappe.db.savepoint("customer_contact_test")
		self.addCleanup(frappe.db.rollback, save_point="customer_contact_test")
		self.customer = frappe.get_doc({"doctype": "Customer", "customer_name": "Contact Test " + frappe.generate_hash(length=8),
			"customer_type": "Company", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}), "territory": frappe.db.get_value("Territory", {"is_group": 0})}).insert()


	def test_selected_person_through_invoice(self):
		item = frappe.get_doc({"doctype": "Item", "item_code": "Contact Test " + frappe.generate_hash(length=8),
			"item_group": frappe.db.get_value("Item Group", {"is_group": 0}), "stock_uom": "Nos", "is_stock_item": 0}).insert()
		for index in (1, 2):
			with self.subTest(person=index):
				contact = frappe.get_doc({"doctype": "Contact", "first_name": f"Person {index}",
					"is_primary_contact": index == 1,
					"email_ids": [{"email_id": f"person{index}@example.com", "is_primary": 1}],
					"phone_nos": [{"phone": f"050000000{index}", "is_primary_mobile_no": 1}],
					"links": [{"link_doctype": "Customer", "link_name": self.customer.name}]}).insert()
				count = frappe.db.count("Contact")
				lead = frappe.get_doc({"doctype": "Lead", "first_name": f"Enquiry {index}",
					"customer": self.customer.name, "custom_contact_person": contact.name}).insert()
				self.assertEqual(frappe.db.count("Contact"), count)
				self.assertEqual(lead.custom_contact_email, contact.email_id)
				opp = make_opportunity(lead.name).insert()
				self.assertEqual(opp.opportunity_from, "Customer")
				self.check_contact(opp, contact)
				self.check_contact(opportunity_quotation(opp.name), contact)
				quotation = make_quotation(lead.name)
				self.check_contact(quotation, contact)
				self.assertEqual(quotation.party_name, self.customer.name)
				quotation.valid_till = add_days(nowdate(), 30)
				quotation.append("items", {"item_code": item.name, "qty": 1, "rate": 100})
				quotation.insert().submit()
				self.check_contact(make_sales_invoice(quotation.name), contact)
				order = make_sales_order(quotation.name)
				order.delivery_date = add_days(nowdate(), 7)
				for row in order.items:
					row.delivery_date = order.delivery_date
				order.insert().submit()
				self.check_contact(order, contact)
				invoice = order_invoice(order.name).insert()
				self.check_contact(invoice, contact)
				self.assertEqual(invoice.customer, self.customer.name)

	def test_reject_unrelated_contact(self):
		contact = frappe.get_doc({"doctype": "Contact", "first_name": "Unrelated"}).insert()
		with self.assertRaises(frappe.ValidationError):
			frappe.get_doc({"doctype": "Lead", "first_name": "Invalid Contact",
				"customer": self.customer.name, "custom_contact_person": contact.name}).insert()

	def check_contact(self, doc, contact):
		self.assertEqual(doc.contact_person, contact.name)
		self.assertEqual(doc.contact_display, contact.full_name)
		self.assertEqual(doc.contact_email, contact.email_id)
		self.assertEqual(doc.contact_mobile, contact.mobile_no)
