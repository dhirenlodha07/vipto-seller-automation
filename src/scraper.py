import os
import requests


def fetch_from_serpapi(location, category, limit=15):
    api_key = os.getenv("SERPAPI_KEY")
    if not api_key:
        return None

    params = {
        "engine": "google_maps",
        "q": f"{category} in {location}",
        "type": "search",
        "api_key": api_key,
    }

    response = requests.get("https://serpapi.com/search.json", params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    results = []
    for item in data.get("local_results", [])[:limit]:
        results.append({
            "store_name": item.get("title", ""),
            "phone": item.get("phone", ""),
            "address": item.get("address", ""),
            "website": item.get("website", ""),
            "rating": item.get("rating", ""),
            "maps_link": f"https://www.google.com/maps/place/?q=place_id:{item.get('place_id', '')}" if item.get("place_id") else "",
            "source": "Google Maps (SerpAPI)",
        })
    return results


def fetch_from_osm(location, category, limit=15):
    geo_res = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={"q": location, "format": "json", "limit": 1},
        headers={"User-Agent": "vipto-seller-automation/1.0"},
        timeout=15,
    )
    geo_res.raise_for_status()
    geo_data = geo_res.json()
    if not geo_data:
        return []

    lat = float(geo_data[0]["lat"])
    lon = float(geo_data[0]["lon"])

    cat_lower = category.lower()
    if "sport" in cat_lower:
        shop_filter = '["shop"~"sports|outdoor|bicycle"]'
    elif "electron" in cat_lower or "mobile" in cat_lower:
        shop_filter = '["shop"~"electronics|mobile_phone|computer"]'
    else:
        shop_filter = '["shop"~"clothes|boutique|shoes|fashion|apparel"]'

    query = f"""
    [out:json][timeout:25];
    (
      node{shop_filter}(around:5000,{lat},{lon});
      way{shop_filter}(around:5000,{lat},{lon});
    );
    out center {limit};
    """

    overpass_res = requests.post(
        "https://overpass-api.de/api/interpreter",
        data={"data": query},
        timeout=30,
    )
    overpass_res.raise_for_status()
    elements = overpass_res.json().get("elements", [])

    results = []
    for el in elements[:limit]:
        tags = el.get("tags", {})
        name = tags.get("name")
        if not name:
            continue

        el_lat = el.get("lat") or el.get("center", {}).get("lat", "")
        el_lon = el.get("lon") or el.get("center", {}).get("lon", "")
        phone = tags.get("phone") or tags.get("contact:phone") or tags.get("contact:whatsapp") or ""
        address_parts = [
            tags.get("addr:housenumber", ""),
            tags.get("addr:street", ""),
            tags.get("addr:suburb", ""),
            tags.get("addr:city", location),
        ]
        address = ", ".join([p for p in address_parts if p])

        results.append({
            "store_name": name,
            "phone": phone,
            "address": address,
            "website": tags.get("website") or tags.get("contact:instagram") or "",
            "rating": "",
            "maps_link": f"https://www.google.com/maps?q={el_lat},{el_lon}" if el_lat and el_lon else "",
            "source": "OpenStreetMap",
        })
    return results


def fetch_nearby_sellers(location, category, limit=15):
    serp_results = fetch_from_serpapi(location, category, limit)
    if serp_results is not None:
        return serp_results
    return fetch_from_osm(location, category, limit)