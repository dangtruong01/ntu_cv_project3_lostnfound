"""
database.py — Data structures, CRUD operations, JSON persistence, sample data
Member 1's module
"""

import json
import os
from datetime import datetime, timedelta
import random


def load_records(filepath: str = "data/records.json") -> list:
    # CT: Abstraction — hides file I/O behind a clean interface
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_records(records: list, filepath: str = "data/records.json") -> None:
    # CT: Abstraction — auto-creates directory, handles serialization
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)


def add_record(records: list, data: dict) -> list:
    # CT: Decomposition — separates record creation from storage
    now = datetime.now()
    new_id = max((r["id"] for r in records), default=0) + 1
    record = {
        "id": new_id,
        "type": data.get("type", "lost"),
        "category": data.get("category", "Others"),
        "title": data.get("title", ""),
        "description": data.get("description", ""),
        "building_id": data.get("building_id", "HIVE"),
        "location_detail": data.get("location_detail", ""),
        "date_reported": now.strftime("%Y-%m-%d"),
        "time_reported": now.strftime("%H:%M"),
        "reporter_name": data.get("reporter_name", ""),
        "contact": data.get("contact", ""),
        "status": "open",
        "matched_id": None,
    }
    records.append(record)
    return records


def update_record(records: list, record_id: int, field: str, value) -> bool:
    for r in records:
        if r["id"] == record_id:
            r[field] = value
            return True
    return False


def delete_record(records: list, record_id: int) -> list:
    return [r for r in records if r["id"] != record_id]


def get_by_id(records: list, record_id: int) -> dict | None:
    for r in records:
        if r["id"] == record_id:
            return r
    return None


def get_records_by_building(records: list, building_id: str) -> list:
    # CT: Abstraction — filters records by building for location-based queries
    return [r for r in records if r["building_id"] == building_id]


def get_activity_summary(records: list) -> dict:
    """Groups records by date for a mini timeline overview."""
    # CT: Decomposition — separates temporal analysis from display
    from collections import defaultdict
    by_date = defaultdict(list)
    for r in records:
        by_date[r["date_reported"]].append(r)
    timeline = []
    for date in sorted(by_date.keys(), reverse=True):
        day_records = by_date[date]
        timeline.append({
            "date": date,
            "count": len(day_records),
            "lost": sum(1 for r in day_records if r["type"] == "lost"),
            "found": sum(1 for r in day_records if r["type"] == "found"),
        })
    return {"timeline": timeline, "active_days": len(by_date)}


def get_sample_data() -> list:
    """Returns 18 realistic sample records with a mix of types, buildings, categories, and statuses."""
    today = datetime.now()
    records = [
        # --- Open lost items ---
        {
            "id": 1, "type": "lost", "category": "Electronics",
            "title": "Black Sony WH-1000XM5 headphones",
            "description": "Noise-cancelling headphones in matte black. Left on the table after eating lunch. Has a small scratch on the left ear cup.",
            "building_id": "SSFOOD", "location_detail": "Table near the drinks stall, level 1",
            "date_reported": (today - timedelta(days=1)).strftime("%Y-%m-%d"), "time_reported": "13:45",
            "reporter_name": "Vanessa Loh", "contact": "vanessa.loh@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 2, "type": "lost", "category": "Cards & IDs",
            "title": "EZ-Link card with $15 stored value",
            "description": "Green SimplyGo EZ-Link card. Was using it at the MRT gantry and might have dropped it on the way to class.",
            "building_id": "JW5", "location_detail": "Path between JW5 MRT and South Spine",
            "date_reported": (today - timedelta(days=3)).strftime("%Y-%m-%d"), "time_reported": "08:50",
            "reporter_name": "Darren Koh", "contact": "91234567",
            "status": "open", "matched_id": None,
        },
        {
            "id": 3, "type": "lost", "category": "Keys",
            "title": "Toyota car key with black fob",
            "description": "Toyota Corolla key with remote fob and a small Rilakkuma charm attached. Parked at North Hill carpark.",
            "building_id": "MAE", "location_detail": "Lecture hall LT2A, back row",
            "date_reported": (today - timedelta(days=5)).strftime("%Y-%m-%d"), "time_reported": "17:30",
            "reporter_name": "Michelle Tay", "contact": "michelle.t@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 4, "type": "lost", "category": "Bags",
            "title": "Red North Face sling bag",
            "description": "Small red sling bag with a power bank and earphones inside. Was at a group project meeting and forgot to pick it up.",
            "building_id": "HIVE", "location_detail": "Level 3, pod closest to the lift",
            "date_reported": (today - timedelta(days=2)).strftime("%Y-%m-%d"), "time_reported": "15:20",
            "reporter_name": "Ryan Goh", "contact": "ryan.goh@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 5, "type": "lost", "category": "Stationery",
            "title": "iPad Air 5 with green magnetic case",
            "description": "Space grey iPad Air with a dark green folio case. Was taking notes in tutorial and left it behind after class ended.",
            "building_id": "WKWSCI", "location_detail": "Tutorial room TR+4, level 2",
            "date_reported": (today - timedelta(days=6)).strftime("%Y-%m-%d"), "time_reported": "10:15",
            "reporter_name": "Isabelle Ng", "contact": "isabelle.ng@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 6, "type": "lost", "category": "Clothing",
            "title": "Black Uniqlo puffer jacket (size L)",
            "description": "Lightweight black puffer jacket from Uniqlo, size L. Hung it on the chair and walked off without it.",
            "building_id": "LIB", "location_detail": "Level 4 quiet zone, seat near the window",
            "date_reported": (today - timedelta(days=4)).strftime("%Y-%m-%d"), "time_reported": "21:00",
            "reporter_name": "Hafiz Rahman", "contact": "hafiz.r@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        # --- Open found items ---
        {
            "id": 7, "type": "found", "category": "Electronics",
            "title": "Sony over-ear headphones (black)",
            "description": "Found a pair of black Sony headphones on a food court table. Seems new-ish, left next to an empty tray.",
            "building_id": "SSFOOD", "location_detail": "Collected by the drink stall auntie",
            "date_reported": (today - timedelta(days=1)).strftime("%Y-%m-%d"), "time_reported": "16:30",
            "reporter_name": "Chloe Sim", "contact": "chloe.sim@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 8, "type": "found", "category": "Cards & IDs",
            "title": "Green EZ-Link card near MRT station",
            "description": "Picked up a green EZ-Link card on the ground just outside the MRT gantry. No name on it.",
            "building_id": "JW5", "location_detail": "On the floor near tap-out gantry",
            "date_reported": (today - timedelta(days=2)).strftime("%Y-%m-%d"), "time_reported": "09:40",
            "reporter_name": "Brandon Yeo", "contact": "brandon.y@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 9, "type": "found", "category": "Keys",
            "title": "Car key fob with bear charm",
            "description": "Found a car key with a small brown bear keychain dangling off it. Was lying under a bench along the walkway.",
            "building_id": "CEE", "location_detail": "Covered walkway between CEE and North Spine",
            "date_reported": (today - timedelta(days=4)).strftime("%Y-%m-%d"), "time_reported": "12:10",
            "reporter_name": "Alyssa Tan", "contact": "98761234",
            "status": "open", "matched_id": None,
        },
        {
            "id": 10, "type": "found", "category": "Sports",
            "title": "Wilson tennis racket (Pro Staff)",
            "description": "Found a Wilson Pro Staff racket left on the bench after the courts closed. Black frame with red accents.",
            "building_id": "SRC", "location_detail": "Bench outside tennis court 2",
            "date_reported": (today - timedelta(days=7)).strftime("%Y-%m-%d"), "time_reported": "22:15",
            "reporter_name": "Deepak Singh", "contact": "deepak.s@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        {
            "id": 11, "type": "found", "category": "Stationery",
            "title": "Blue Parker fountain pen",
            "description": "Found an elegant blue Parker pen on the lecture hall desk. Gold clip, looks expensive. Kept with the SSS office.",
            "building_id": "SSS", "location_detail": "LT26, front row desk",
            "date_reported": (today - timedelta(days=8)).strftime("%Y-%m-%d"), "time_reported": "14:00",
            "reporter_name": "Jia Xin", "contact": "jiaxin.w@e.ntu.edu.sg",
            "status": "open", "matched_id": None,
        },
        # --- Matched pairs ---
        {
            "id": 12, "type": "lost", "category": "Electronics",
            "title": "Teal JBL Flip 6 Bluetooth speaker",
            "description": "Lost my JBL Flip 6 in teal colour. Was using it in the hall lounge for a birthday party and forgot to bring it back.",
            "building_id": "HALL4", "location_detail": "Common lounge, ground floor",
            "date_reported": (today - timedelta(days=9)).strftime("%Y-%m-%d"), "time_reported": "23:30",
            "reporter_name": "Timothy Ong", "contact": "timothy.ong@e.ntu.edu.sg",
            "status": "matched", "matched_id": 13,
        },
        {
            "id": 13, "type": "found", "category": "Electronics",
            "title": "JBL speaker (teal) in Hall 4",
            "description": "Found a teal JBL portable speaker behind the sofa in the Hall 4 lounge. Still had battery when I tested it.",
            "building_id": "HALL4", "location_detail": "Behind sofa in common lounge",
            "date_reported": (today - timedelta(days=8)).strftime("%Y-%m-%d"), "time_reported": "10:00",
            "reporter_name": "Rachel Kwok", "contact": "rachel.k@e.ntu.edu.sg",
            "status": "matched", "matched_id": 12,
        },
        {
            "id": 14, "type": "lost", "category": "Bags",
            "title": "Beige canvas tote bag with textbooks",
            "description": "Plain beige canvas tote with two hardcover textbooks and a pencil case inside. Left it on the bench after sketching outside.",
            "building_id": "ADM", "location_detail": "Outdoor bench near the green wall",
            "date_reported": (today - timedelta(days=11)).strftime("%Y-%m-%d"), "time_reported": "16:00",
            "reporter_name": "Zulkifli Bin Ahmad", "contact": "zulkifli.a@e.ntu.edu.sg",
            "status": "matched", "matched_id": 15,
        },
        {
            "id": 15, "type": "found", "category": "Bags",
            "title": "Canvas tote with art books at ADM",
            "description": "Found a beige tote bag with some thick art books and stationery at the ADM courtyard. Left it with the security guard.",
            "building_id": "ADM", "location_detail": "Security counter, level 1",
            "date_reported": (today - timedelta(days=10)).strftime("%Y-%m-%d"), "time_reported": "09:20",
            "reporter_name": "Natasha Chong", "contact": "natasha.c@e.ntu.edu.sg",
            "status": "matched", "matched_id": 14,
        },
        # --- Claimed / Resolved ---
        {
            "id": 16, "type": "lost", "category": "Electronics",
            "title": "HP 65W laptop charger (USB-C)",
            "description": "Black HP USB-C charger, 65 watts. Left it plugged into the socket after finishing lab work.",
            "building_id": "EEE", "location_detail": "Digital Systems Lab, bench 5",
            "date_reported": (today - timedelta(days=14)).strftime("%Y-%m-%d"), "time_reported": "18:45",
            "reporter_name": "Vivek Nair", "contact": "vivek.n@e.ntu.edu.sg",
            "status": "claimed", "matched_id": 17,
        },
        {
            "id": 17, "type": "found", "category": "Electronics",
            "title": "Laptop charger found in EEE lab",
            "description": "Black USB-C laptop charger left plugged in at the lab bench. Has an HP logo on it. Kept with the lab technician.",
            "building_id": "EEE", "location_detail": "Digital Systems Lab, technician office",
            "date_reported": (today - timedelta(days=13)).strftime("%Y-%m-%d"), "time_reported": "08:30",
            "reporter_name": "Samantha Foo", "contact": "samantha.foo@e.ntu.edu.sg",
            "status": "claimed", "matched_id": 16,
        },
        {
            "id": 18, "type": "found", "category": "Others",
            "title": "Clear umbrella with cat print pattern",
            "description": "Transparent dome umbrella with cartoon cat pattern. Left in the umbrella rack near the food court entrance for over a week.",
            "building_id": "NSFOOD", "location_detail": "Umbrella rack at entrance",
            "date_reported": (today - timedelta(days=18)).strftime("%Y-%m-%d"), "time_reported": "07:00",
            "reporter_name": "Wei Jie", "contact": "weijie.l@e.ntu.edu.sg",
            "status": "resolved", "matched_id": None,
        },
    ]
    return records


if __name__ == "__main__":
    # Quick standalone test
    records = get_sample_data()
    print(f"Sample data: {len(records)} records")
    save_records(records)
    loaded = load_records()
    print(f"Loaded back: {len(loaded)} records")
    assert len(loaded) == len(records)
    print("All database tests passed!")
