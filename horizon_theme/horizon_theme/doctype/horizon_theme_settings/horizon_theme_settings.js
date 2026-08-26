// Button fields in Frappe do nothing on click without a client-side handler
// wired to them — this is that handler, scoped to this one settings form.
// It's a fundamentally different, much lower-risk category of JS than
// horizon_rail.js: it only runs on this specific admin page, calls a
// whitelisted method on OUR OWN doctype, and touches nothing of Frappe's
// internal DOM or data.
frappe.ui.form.on("Horizon Theme Settings", {
	reset_to_defaults(frm) {
		frappe.confirm(
			"هيرجّع كل القيم للافتراضي — تأكيد؟",
			() => {
				frm.call("reset_to_defaults").then(() => {
					frm.reload_doc();
					frappe.show_alert({ message: "تم الاسترجاع", indicator: "green" });
				});
			}
		);
	},
});
