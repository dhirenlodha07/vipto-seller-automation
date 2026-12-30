import argparse
from dotenv import load_dotenv
from src.scraper import fetch_nearby_sellers
from src.ai_qualifier import qualify_leads
from src.notion_crm import save_to_csv, push_to_notion


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Vipto Nearby Seller Data Automation")
    parser.add_argument("--location", required=True, help="Target location, e.g., 'Katraj, Pune'")
    parser.add_argument("--category", default="Fashion", help="Store category, e.g., 'Sports', 'Fashion'")
    parser.add_argument("--limit", type=int, default=15, help="Max leads to fetch")
    parser.add_argument("--output", default="sample_output.csv", help="CSV output filename")
    args = parser.parse_args()

    print(f"Fetching {args.category} stores near {args.location}...")
    raw_leads = fetch_nearby_sellers(args.location, args.category, args.limit)
    print(f"Found {len(raw_leads)} raw listings.")

    print("Qualifying leads...")
    qualified = qualify_leads(raw_leads, args.location, args.category)
    print(f"Qualified {len(qualified)} leads.")

    csv_path = save_to_csv(qualified, args.output)
    print(f"Saved CSV backup to {csv_path}")

    notion_status = push_to_notion(qualified)
    if notion_status["skipped"]:
        print(f"Notion sync skipped: {notion_status['reason']}")
    else:
        print(f"Synced {notion_status['synced']} leads to Notion CRM.")


if __name__ == "__main__":
    main()