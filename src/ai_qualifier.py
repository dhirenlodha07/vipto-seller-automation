import json
import os
import re
from google import genai


def clean_indian_phone(raw_phone):
    if not raw_phone:
        return ""
    digits = re.sub(r"\D", "", str(raw_phone))
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits if len(digits) == 10 else ""


def fallback_qualify(raw_leads, target_category):
    qualified = []
    for lead in raw_leads:
        phone = clean_indian_phone(lead.get("phone", ""))
        score = "High" if phone and lead.get("address") else ("Medium" if lead.get("address") else "Low")
        qualified.append({
            "store_name": lead.get("store_name", "").strip(),
            "whatsapp_number": phone,
            "category": target_category,
            "address": lead.get("address", ""),
            "website": lead.get("website", ""),
            "maps_link": lead.get("maps_link", ""),
            "lead_quality": score,
        })
    return qualified


def qualify_leads(raw_leads, location, target_category):
    if not raw_leads:
        return []

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return fallback_qualify(raw_leads, target_category)

    client = genai.Client(api_key=api_key)
    prompt = f"""
    You are a B2B lead qualification assistant for Vipto, a hyperlocal retail platform in India.
    Target location: {location}
    Target category: {target_category}

    Given the raw local business list below:
    1. Remove non-retail businesses (gyms, repair-only centers, residences, or irrelevant places).
    2. Normalize each phone number to a clean 10-digit Indian mobile number (empty string if invalid or landline).
    3. Map category strictly to one of: Fashion, Sports, Electronics, Other.
    4. Assign lead_quality: "High" (has valid 10-digit phone + address), "Medium" (address only), or "Low".

    Return ONLY a valid JSON array of objects with exact keys:
    store_name, whatsapp_number, category, address, website, maps_link, lead_quality

    Raw leads:
    {json.dumps(raw_leads, indent=2)}
    """

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        text = response.text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.DOTALL)
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return parsed
    except Exception:
        pass

    return fallback_qualify(raw_leads, target_category)