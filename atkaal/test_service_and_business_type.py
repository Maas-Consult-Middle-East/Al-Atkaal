import unittest

import frappe
from erpnext.crm.doctype.lead.lead import make_opportunity, make_quotation
from erpnext.crm.doctype.opportunity.opportunity import make_quotation as opportunity_quotation


class TestServiceAndBusinessType(unittest.TestCase):
	def setUp(self):
		frappe.db.savepoint("service_business_type_test")

	def tearDown(self):
		frappe.db.rollback(save_point="service_business_type_test")

	def test_conversion_paths(self):
		self.check_conversion_paths(
			"custom_service_and_business_type",
			["Services", "Trading", "Manpower Service", "Maintenance Contract"],
		)

	def test_customer_opportunity_status_conversion_paths(self):
		self.check_conversion_paths("custom_customer_opportunity_status", ["Bidding", "In Hand"])

	def check_conversion_paths(self, field, options):
		for doctype in ("Lead", "Opportunity", "Quotation"):
			self.assertEqual(frappe.get_meta(doctype).get_field(field).options.split("\n"), ["", *options])
		for value in ["", *options]:
			with self.subTest(value=value):
				lead = frappe.get_doc({
					"doctype": "Lead", "first_name": "Service type conversion test",
					"company_name": "Service type conversion test", field: value,
				}).insert()
				self.assertEqual(make_quotation(lead.name).get(field) or "", value)
				opportunity = make_opportunity(lead.name)
				self.assertEqual(opportunity.get(field) or "", value)
				opportunity.insert()
				self.assertEqual(opportunity_quotation(opportunity.name).get(field) or "", value)
				# A selection updated on Opportunity is the one carried to Quotation.
				opportunity.set(field, options[-1])
				opportunity.save()
				self.assertEqual(opportunity_quotation(opportunity.name).get(field), options[-1])
