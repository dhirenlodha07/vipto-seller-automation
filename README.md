# Vipto Nearby Seller Data Automation

An automated Python pipeline that discovers nearby local retail stores by location and category, qualifies and cleans lead data using Google Gemini AI, and syncs structured leads directly into a Notion CRM database with a local CSV backup.

## Architecture

```text
Location + Category Input
        │
        ▼
[1. Discovery]  src/scraper.py       → SerpAPI (Google Maps) with OpenStreetMap fallback
        │
        ▼
[2. AI Filter]  src/ai_qualifier.py  → Gemini 2.5 Flash (filters non-retail, cleans 10-digit Indian numbers, scores leads)
        │
        ▼
[3. CRM Sync]   src/notion_crm.py    → Notion Database API + local CSV export
```

## Project Structure

```text
vipto-seller-automation/
├── src/
│   ├── __init__.py
│   ├── scraper.py        # Google Maps (SerpAPI) + OpenStreetMap fallback
│   ├── ai_qualifier.py   # Gemini AI filtering, phone normalization, lead scoring
│   └── notion_crm.py     # Notion CRM integration & CSV export
├── screenshots/
│   └── notion_crm.png    # Synced Notion CRM database proof
├── main.py               # CLI entry point
├── sample_output.csv     # Sample Pune run output
├── bangalore_sample.csv  # Sample Bangalore run output
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
└── .gitignore
```

## Quick Start

1. **Clone & set up environment**
   ```bash
   git clone [https://github.com/dhirenlodha07/vipto-seller-automation.git](https://github.com/dhirenlodha07/vipto-seller-automation.git)
   cd vipto-seller-automation
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**
   Copy `.env.example` to `.env` and add your keys:
   ```env
   GEMINI_API_KEY=your_gemini_api_key
   SERPAPI_KEY=your_serpapi_key_optional
   NOTION_TOKEN=your_notion_integration_token_optional
   NOTION_DATABASE_ID=your_notion_database_id_optional
   ```
   *(If `SERPAPI_KEY` is omitted, the script automatically falls back to OpenStreetMap. If Notion keys are omitted, it still exports the CSV backup.)*

3. **Run the pipeline**
   ```bash
   python main.py --location "Katraj, Pune" --category "Fashion" --limit 5
   ```
   To save to a custom CSV filename:
   ```bash
   python main.py --location "Indiranagar, Bangalore" --category "Sports" --limit 5 --output bangalore_sample.csv
   ```

## Sample Output

* **Pune CSV Output:** See [`sample_output.csv`](./sample_output.csv) for qualified Fashion leads from Katraj, Pune.
* **Bangalore CSV Output:** See [`bangalore_sample.csv`](./bangalore_sample.csv) for qualified Sports leads from Indiranagar, Bangalore.
* **Notion CRM Sync:**

![Notion CRM Sync](screenshots/notion_crm.png)
