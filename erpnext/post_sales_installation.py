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
    if not frappe.db.exists("Customer Group", "Unnat Didi SHG"):
        frappe.get_doc({
            "doctype": "Customer Group",
            "customer_group_name": "Unnat Didi SHG",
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


def move_home_pages_to_desk():
    """Frappe 16 serves the desk at /desk; before that it was /app.

    A browser that asks for /app/... is redirected, but a home page stored on a role is used
    as it is. With "/app/point-of-sale" on the Center User role, logging in ended on
    "Page not found". Stored home pages that still point at /app are moved to /desk, on every
    migrate, so a restored backup of an older site is corrected too.
    """
    if int(frappe.__version__.split(".")[0]) < 16:
        return

    changed = False
    for role in frappe.get_all("Role", filters={"home_page": ["like", "%app%"]}, fields=["name", "home_page"]):
        old = (role.home_page or "").strip()
        path = old.lstrip("/")
        if path != "app" and not path.startswith("app/"):
            continue
        new = "/desk" + path[len("app"):]
        frappe.db.set_value("Role", role.name, "home_page", new)
        changed = True
        print(f"Home page of role {role.name}: {old} -> {new}")

    if changed:
        frappe.db.commit()
        frappe.clear_cache()

