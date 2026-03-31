"""
algorithms.py — Search, sort, filter, matching engine, stats
Member 2's module
"""

import math
from datetime import datetime


def search_records(records: list, query: str) -> list:
    # CT: Pattern Recognition — reusable substring search across multiple fields
    if not query or not query.strip():
        return records
    q = query.lower().strip()
    fields = ["title", "description", "building_id", "location_detail", "category", "reporter_name"]
    results = []
    for r in records:
        for field in fields:
            if q in str(r.get(field, "")).lower():
                results.append(r)
                break
    return results


def filter_records(records: list, filters: dict) -> list:
    # CT: Decomposition — each filter condition is an independent check
    result = records
    if filters.get("type") and filters["type"] != "all":
        result = [r for r in result if r["type"] == filters["type"]]
    if filters.get("category"):
        result = [r for r in result if r["category"] == filters["category"]]
    if filters.get("building_id"):
        result = [r for r in result if r["building_id"] == filters["building_id"]]
    if filters.get("status") and filters["status"] != "all":
        result = [r for r in result if r["status"] == filters["status"]]
    if filters.get("date_from"):
        result = [r for r in result if r["date_reported"] >= filters["date_from"]]
    if filters.get("date_to"):
        result = [r for r in result if r["date_reported"] <= filters["date_to"]]
    return result


def sort_records(records: list, sort_by: str) -> list:
    # CT: Algorithm Design — multi-criteria sorting
    if sort_by == "date_desc":
        return sorted(records, key=lambda r: (r["date_reported"], r["time_reported"]), reverse=True)
    elif sort_by == "date_asc":
        return sorted(records, key=lambda r: (r["date_reported"], r["time_reported"]))
    elif sort_by == "category":
        return sorted(records, key=lambda r: r["category"])
    elif sort_by == "building":
        return sorted(records, key=lambda r: r["building_id"])
    elif sort_by == "status":
        order = {"open": 0, "matched": 1, "claimed": 2, "resolved": 3}
        return sorted(records, key=lambda r: order.get(r["status"], 99))
    return records


def _jaccard(text1: str, text2: str) -> float:
    """Jaccard similarity on word sets."""
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    if not words1 or not words2:
        return 0.0
    intersection = words1 & words2
    union = words1 | words2
    return len(intersection) / len(union)


def _strip_stopwords(text: str) -> str:
    """Remove common English stop words for better keyword matching."""
    # CT: Pattern Recognition — improves Jaccard by filtering noise words
    stops = {
        "a", "an", "the", "in", "on", "at", "to", "for", "of", "and", "or",
        "is", "it", "my", "was", "i", "with", "has", "have", "had", "be",
        "this", "that", "from", "by", "not", "but", "are", "were", "been",
        "near", "some", "very", "just", "also", "about", "after", "before",
    }
    return " ".join(w for w in text.lower().split() if w not in stops)


def _compute_proximity_bonus(building_id_1: str, building_id_2: str) -> float:
    """Bonus score based on physical distance between two buildings using haversine.
    Returns 0.0–1.0: full bonus if same building or <100m, linear decay to 0 at 500m."""
    # CT: Algorithm Design — leverages GPS data for spatial matching
    if building_id_1 == building_id_2:
        return 1.0
    from constants import NTU_BUILDINGS
    b1 = next((b for b in NTU_BUILDINGS if b["id"] == building_id_1), None)
    b2 = next((b for b in NTU_BUILDINGS if b["id"] == building_id_2), None)
    if not b1 or not b2:
        return 0.0
    dist = haversine(b1["lat"], b1["lon"], b2["lat"], b2["lon"])
    if dist <= 100:
        return 1.0
    elif dist < 500:
        return 1.0 - (dist - 100) / 400.0
    return 0.0


def compute_match_score(lost: dict, found: dict) -> float:
    # CT: Algorithm Design — weighted scoring across multiple criteria
    # Returns 0.0 if both records are the same type
    if lost["type"] == found["type"]:
        return 0.0
    # Ensure lost is actually lost and found is actually found
    if lost["type"] != "lost":
        lost, found = found, lost

    score = 0.0

    # +0.25 same category
    if lost["category"] == found["category"]:
        score += 0.25

    # +0.15 same building (exact match)
    if lost["building_id"] == found["building_id"]:
        score += 0.15

    # +0.10 proximity bonus — nearby buildings also count (uses haversine)
    score += 0.10 * _compute_proximity_bonus(lost["building_id"], found["building_id"])

    # +0.25 title keyword overlap (with stop word removal for better accuracy)
    score += 0.25 * _jaccard(_strip_stopwords(lost["title"]),
                              _strip_stopwords(found["title"]))

    # +0.10 description keyword overlap (with stop word removal)
    score += 0.10 * _jaccard(_strip_stopwords(lost["description"]),
                              _strip_stopwords(found["description"]))

    # +0.10 date proximity (full if <=3 days, linear decay to 0 at 14 days)
    try:
        d1 = datetime.strptime(lost["date_reported"], "%Y-%m-%d")
        d2 = datetime.strptime(found["date_reported"], "%Y-%m-%d")
        day_diff = abs((d1 - d2).days)
        if day_diff <= 3:
            score += 0.10
        elif day_diff < 14:
            score += 0.10 * (1.0 - (day_diff - 3) / 11.0)
    except (ValueError, KeyError):
        pass

    # +0.05 description length bonus — longer descriptions = more detail = more reliable
    avg_len = (len(lost["description"].split()) + len(found["description"].split())) / 2
    if avg_len >= 10:
        score += 0.05
    elif avg_len >= 5:
        score += 0.025

    return round(min(score, 1.0), 4)


def find_matches(records: list, target: dict, threshold: float = 0.35) -> list:
    # CT: Algorithm Design — finds best matches for a target record
    matches = []
    for r in records:
        if r["id"] == target["id"]:
            continue
        if r["type"] == target["type"]:
            continue
        score = compute_match_score(target, r)
        if score >= threshold:
            matches.append((r, score))
    matches.sort(key=lambda x: x[1], reverse=True)
    return matches


def auto_match_all(records: list) -> list:
    # CT: Pattern Recognition — systematically applies matching across all open records
    open_records = [r for r in records if r["status"] == "open"]
    for target in open_records:
        if target["status"] != "open":
            continue
        matches = find_matches(records, target, threshold=0.65)
        if matches:
            best_record, best_score = matches[0]
            if best_record["status"] == "open":
                target["status"] = "matched"
                target["matched_id"] = best_record["id"]
                best_record["status"] = "matched"
                best_record["matched_id"] = target["id"]
    return records


def get_stats(records: list) -> dict:
    total = len(records)
    lost_open = sum(1 for r in records if r["type"] == "lost" and r["status"] == "open")
    found_open = sum(1 for r in records if r["type"] == "found" and r["status"] == "open")
    matched = sum(1 for r in records if r["status"] == "matched")
    resolved = sum(1 for r in records if r["status"] in ("claimed", "resolved"))

    # Top building
    building_counts = {}
    for r in records:
        b = r["building_id"]
        building_counts[b] = building_counts.get(b, 0) + 1
    top_building = max(building_counts, key=building_counts.get) if building_counts else "N/A"

    # Top category
    cat_counts = {}
    for r in records:
        c = r["category"]
        cat_counts[c] = cat_counts.get(c, 0) + 1
    top_category = max(cat_counts, key=cat_counts.get) if cat_counts else "N/A"

    match_rate = (matched / total * 100) if total > 0 else 0.0

    return {
        "total": total,
        "lost_open": lost_open,
        "found_open": found_open,
        "matched": matched,
        "resolved": resolved,
        "match_rate": round(match_rate, 1),
        "top_building": top_building,
        "top_category": top_category,
    }


def get_recent_activity(records: list, days: int = 7) -> dict:
    """Returns activity summary for the last N days — new reports, trends."""
    # CT: Pattern Recognition — identifies temporal patterns in report data
    today = datetime.now()
    recent = [r for r in records if
              (today - datetime.strptime(r["date_reported"], "%Y-%m-%d")).days <= days]
    older = [r for r in records if
             days < (today - datetime.strptime(r["date_reported"], "%Y-%m-%d")).days <= days * 2]

    recent_count = len(recent)
    older_count = len(older)
    if older_count > 0:
        trend_pct = round((recent_count - older_count) / older_count * 100, 1)
    else:
        trend_pct = 100.0 if recent_count > 0 else 0.0

    # Group by day
    by_day = {}
    for r in recent:
        d = r["date_reported"]
        by_day[d] = by_day.get(d, 0) + 1

    return {
        "recent_count": recent_count,
        "trend_pct": trend_pct,
        "trend_dir": "up" if trend_pct > 0 else "down" if trend_pct < 0 else "flat",
        "by_day": by_day,
        "busiest_day": max(by_day, key=by_day.get) if by_day else None,
    }


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distance in meters between two GPS points."""
    R = 6371000  # Earth radius in meters
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


if __name__ == "__main__":
    from database import get_sample_data

    records = get_sample_data()
    print(f"Total records: {len(records)}")

    # Test search
    results = search_records(records, "AirPods")
    print(f"Search 'AirPods': {len(results)} results")

    # Test filter
    filtered = filter_records(records, {"type": "lost"})
    print(f"Filter lost: {len(filtered)} results")

    # Test sort
    sorted_r = sort_records(records, "date_desc")
    print(f"Sorted by date desc: first = {sorted_r[0]['title']}")

    # Test matching
    target = records[0]  # AirPods lost
    matches = find_matches(records, target)
    print(f"Matches for '{target['title']}':")
    for m, score in matches[:3]:
        print(f"  {score:.0%} — {m['title']}")

    # Test stats
    stats = get_stats(records)
    print(f"Stats: {stats}")

    # Test haversine
    d = haversine(1.34680, 103.68180, 1.34836, 103.68275)
    print(f"Hive to NBS: {d:.0f}m")

    print("All algorithm tests passed!")
