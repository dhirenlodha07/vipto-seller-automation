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