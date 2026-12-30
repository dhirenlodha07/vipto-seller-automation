import csv
import os
from notion_client import Client


def save_to_csv(leads, filepath="sample_output.csv"):
    fieldnames = [
        "store_name",
        "whatsapp_number",
        "category",
        "address",
        "website",
        "maps_link",
        "lead_quality",
    ]
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for lead in leads:
            writer.writerow({k: lead.get(k, "") for k in fieldnames})
    return filepath


def push_to_notion(leads):
    token = os.getenv("NOTION_TOKEN")
    database_id = os.getenv("NOTION_DATABASE_ID")

    if not token or not database_id:
        return {"synced": 0, "skipped": True, "reason": "Notion credentials not configured"}

    notion = Client(auth=token)
    synced = 0

    for lead in leads:
        properties = {
            "Store Name": {
                "title": [{"text": {"content": lead.get("store_name", "Unknown")}}]
            },
            "WhatsApp Number": {
                "rich_text": [{"text": {"content": lead.get("whatsapp_number", "")}}]
            },
            "Category": {
                "select": {"name": lead.get("category", "Other")}
            },
            "Address": {
                "rich_text": [{"text": {"content": lead.get("address", "")}}]
            },
            "Lead Quality": {
                "select": {"name": lead.get("lead_quality", "Medium")}
            },
            "Status": {
                "select": {"name": "New Lead"}
            },
        }
        if lead.get("maps_link"):
            properties["Maps Link"] = {"url": lead["maps_link"]}

        notion.pages.create(parent={"database_id": database_id}, properties=properties)
        synced += 1

    return {"synced": synced, "skipped": False}