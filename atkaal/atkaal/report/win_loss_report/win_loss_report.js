frappe.query_reports["Win Loss Report"] = {
	filters: [
		{fieldname: "group_by", label: __("Group By"), fieldtype: "Select",
			options: ["Salesperson", "Customer"], default: "Salesperson", reqd: 1},
		{fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company",
			default: frappe.defaults.get_user_default("Company")},
		{fieldname: "from_date", label: __("From Date"), fieldtype: "Date"},
		{fieldname: "to_date", label: __("To Date"), fieldtype: "Date"},
		{fieldname: "sales_person", label: __("Sales Person"), fieldtype: "Link", options: "Sales Person"},
		{fieldname: "customer", label: __("Customer"), fieldtype: "Link", options: "Customer"},
	],
};
