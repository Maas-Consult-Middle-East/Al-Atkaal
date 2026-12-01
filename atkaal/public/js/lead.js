frappe.ui.form.on("Lead", {
	setup(frm) {
		frm.set_query("custom_contact_person", () => ({
			query: "frappe.contacts.doctype.contact.contact.contact_query",
			filters: {link_doctype: "Customer", link_name: frm.doc.customer || ""},
		}));
	},
	customer(frm) {
		frm.set_value({custom_contact_person: "", custom_contact_name: "",
			custom_contact_email: "", custom_contact_mobile: ""});
	},
});
