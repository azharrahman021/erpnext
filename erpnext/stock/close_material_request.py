# License: GNU General Public License v3. See license.txt
import frappe
def close_material_requests():
    statuses_to_filter = ["Pending", "Partially Ordered"]
    
    # Get all unclosed Material Requests
    material_requests = frappe.get_all("Material Request",
        filters={"status":["in", statuses_to_filter]},
        fields=["name"]
    )

    for request in material_requests:
        print("Closing Material Request:", request.name)
        mr_doc = frappe.get_doc("Material Request", request.name)
        mr_doc.set_status(update=True, status="stopped")
        update_requested_qty(request.name)
        item_code_list = frappe.get_list("Material Request Item", filters={"parent": request.name}, fields=["item_code"])
        #print("Length of item_code_list:", len(item_code_list))
        item_code_list1 = [item.item_code for item in item_code_list]
        bin_names_list = frappe.get_list("Bin", filters={"item_code": ["in", item_code_list1]}, fields=["name","actual_qty"])
        #print("Length of bin_names_list:", len(bin_names_list))
        for bin_record in bin_names_list:
            #print(bin_record.name)
            #    bin_list = frappe.get_all("bin",filters={"item_code":["in", item_code_list]},fields=["name"])
            #    for requestitem in bin_list:
            #        frappe.db.set_value('tabBin', bin_list.name, {'indented_qty': '0'})

def execute():
    close_material_requests()
def update_requested_qty(mr_doc):
                """update requested qty (before ordered_qty is updated)"""
                item_wh_list = []
                for d in mr_doc.get("items"):
                        if (
                                (not mr_item_rows or d.name in mr_item_rows)
                                and [d.item_code, d.warehouse] not in item_wh_list
                                and d.warehouse
                                and frappe.db.get_value("Item", d.item_code, "is_stock_item") == 1
                        ):
                                item_wh_list.append([d.item_code, d.warehouse])

                for item_code, warehouse in item_wh_list:
                        update_bin_qty(
                                item_code,
                                warehouse,
                                {
                                        "indented_qty": get_indented_qty(item_code, warehouse),
                                },
                        )
    
