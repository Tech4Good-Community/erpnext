import frappe
from frappe.share import set_permission

def share_custom_number_cards_with_everyone():
    cards = ["Improvement in Self Income"]
    

    for card in cards:
        try:
            set_permission(
                doctype="Number Card",
                name=card,
                user=None,           
                permission_to="read",
                value=1,
                everyone=1
            )
            frappe.db.commit()
            print(f"Shared {card} with everyone.")
        except Exception as e:
            frappe.log_error(title="Failed to Share Number Card with Everyone", message=f"{card}: {str(e)}")


@frappe.whitelist()
def setup_center_user_permissions():
    # 1. Ensure Customer Group exists
    if not frappe.db.exists("Customer Group", "Uttam Didi SHG"):
        frappe.get_doc({
            "doctype": "Customer Group",
            "customer_group_name": "Uttam Didi SHG",
            "is_group": 0
        }).insert(ignore_permissions=True)

    # 2. Define target Doctypes and required permissions
    permissions_map = {
        "Item Group": ["read", "export"],
        "POS Settings": ["read", "export"],
        "UOM": ["read", "export"],
        "Sales Invoice": ["read","report", "export"],
    }

    role = "Center User"

    for doctype, perms in permissions_map.items():
        existing_perms = frappe.get_all(
            "Custom DocPerm",
            filters={"role": role, "parent": doctype},
            fields=["permlevel", "read", "export"]
        )

        if not existing_perms:
            doc = frappe.get_doc({
                "doctype": "Custom DocPerm",
                "role": role,
                "parent": doctype,
                "parenttype": "DocType",
                "permlevel": 0,
                "read": 1 if "read" in perms else 0,
                "export": 1 if "export" in perms else 0
            })
            doc.insert(ignore_permissions=True)
        else:
            # Update existing permission if needed
            for p in existing_perms:
                frappe.db.set_value(
                    "Custom DocPerm",
                    {"role": role, "parent": doctype, "permlevel": p.permlevel},
                    {
                        "read": 1 if "read" in perms else 0,
                        "export": 1 if "export" in perms else 0
                    }
                )

    frappe.db.commit()
    print("Permissions for Center User role have been set up.")
