"""
map_generator.py — Folium map builder, generates map.html from current records
Member 3's module (map component)
"""

import folium
import folium.plugins
import webbrowser
import os
from constants import NTU_BUILDINGS, NTU_CENTER, MAP_HTML_PATH


def _get_building(building_id: str) -> dict | None:
    for b in NTU_BUILDINGS:
        if b["id"] == building_id:
            return b
    return None


def building_chip_html(building: dict) -> str:
    """Returns HTML for a building label chip. Shows short name, tooltip shows full name."""
    return (
        f'<div style="'
        f"background: rgba(13,17,23,0.85); "
        f"border: 1px solid #58A6FF; "
        f"color: #58A6FF; "
        f"font-size: 9px; "
        f"font-weight: bold; "
        f"font-family: Consolas, monospace; "
        f"border-radius: 4px; "
        f"padding: 2px 4px; "
        f"white-space: nowrap; "
        f"pointer-events: none; "
        f"text-align: center;"
        f'" title="{building["name"]}">{building["short"]}</div>'
    )


def make_popup_html(record: dict) -> str:
    """Returns styled HTML popup for a report pin — dark theme."""
    type_color = {
        "lost": "#FF5564",
        "found": "#3FB977",
    }
    status_color = {
        "open": "#58A6FF",
        "matched": "#D29922",
        "claimed": "#586069",
        "resolved": "#586069",
    }
    badge_bg = type_color.get(record["type"], "#666")
    status_bg = status_color.get(record["status"], "#666")

    building = _get_building(record["building_id"])
    building_name = building["name"] if building else record["building_id"]

    return f"""
    <div style="font-family: Consolas, monospace; font-size: 13px; min-width: 220px; line-height: 1.4;
                background: #161B22; color: #E6EDF3; padding: 10px; border: 1px solid #30363D; border-radius: 4px;">
        <div style="margin-bottom: 6px;">
            <span style="background: {badge_bg}; color: white; padding: 2px 8px;
                         font-size: 11px; font-weight: bold;
                         text-transform: uppercase;">{record["type"]}</span>
            <span style="background: #30363D; color: #8B949E; padding: 2px 8px;
                         font-size: 11px; margin-left: 4px;">{record["category"]}</span>
        </div>
        <div style="font-weight: bold; font-size: 14px; margin-bottom: 4px; color: #E6EDF3;">{record["title"]}</div>
        <div style="color: #8B949E; font-size: 12px; margin-bottom: 4px;">
            {building_name}<br>
            <span style="color: #586069;">{record["location_detail"]}</span>
        </div>
        <div style="color: #586069; font-size: 11px; margin-bottom: 4px;">
            {record["date_reported"]} at {record["time_reported"]}
        </div>
        <div style="font-size: 12px; margin-bottom: 4px; color: #8B949E;">
            {record["reporter_name"]}<br>
            <span style="font-family: Consolas, monospace; color: #58A6FF;">{record["contact"]}</span>
        </div>
        <div>
            <span style="background: {status_bg}; color: white; padding: 1px 6px;
                         font-size: 10px; text-transform: uppercase;">{record["status"]}</span>
        </div>
    </div>
    """


def build_map(records: list, filter_type: str = "all") -> folium.Map:
    # CT: Abstraction — creates a fully configured map from data
    m = folium.Map(
        location=list(NTU_CENTER),
        zoom_start=16,
        tiles="CartoDB dark_matter",
        max_zoom=19,
        min_zoom=14,
    )

    import math
    from collections import defaultdict

    filtered = records
    if filter_type != "all":
        filtered = [r for r in records if r["type"] == filter_type]

    # Layer 1 — Report pins (rendered FIRST so building chips sit on top)
    color_map = {
        "open_lost":  "#FF5564",
        "open_found": "#3FB977",
        "matched":    "#D29922",
        "claimed":    "#586069",
        "resolved":   "#586069",
    }

    report_layer = folium.FeatureGroup(name="Reports").add_to(m)
    building_counter = defaultdict(int)

    for record in filtered:
        building = _get_building(record["building_id"])
        if not building:
            continue

        if record["status"] in ("matched", "claimed", "resolved"):
            color = color_map[record["status"]]
        else:
            color = color_map.get(f"open_{record['type']}", "#666")

        # Offset pins so they don't stack — spiral outward from building center
        idx = building_counter[record["building_id"]]
        building_counter[record["building_id"]] += 1
        angle = idx * 2.4  # golden angle
        offset_r = 0.00015 * (idx + 1)  # ~17m per step
        lat = building["lat"] + offset_r * math.cos(angle)
        lon = building["lon"] + offset_r * math.sin(angle)

        folium.CircleMarker(
            location=[lat, lon],
            radius=12,
            color="white",
            weight=2,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=folium.Popup(make_popup_html(record), max_width=280),
            tooltip=f"{record['type'].upper()}: {record['title']} — {building['name']}",
        ).add_to(report_layer)

    # Layer 2 — Building name chips (rendered LAST so they always appear on top)
    building_layer = folium.FeatureGroup(name="Building Labels", show=True).add_to(m)
    for building in NTU_BUILDINGS:
        folium.Marker(
            location=[building["lat"], building["lon"]],
            icon=folium.DivIcon(
                html=building_chip_html(building),
                icon_size=(80, 18),
                icon_anchor=(40, 9),
            ),
            tooltip=building["name"],
        ).add_to(building_layer)

    # Layer 3 — Legend (dark themed)
    legend_html = """
    <div style="position: fixed; bottom: 30px; left: 30px; z-index: 1000;
                background: rgba(13,17,23,0.9); padding: 12px 16px; border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.4); font-family: Consolas, monospace;
                font-size: 12px; line-height: 1.8; color: #E6EDF3; border: 1px solid #30363D;">
        <div style="font-weight: bold; margin-bottom: 4px; color: #E6EDF3;">Legend</div>
        <div><span style="display:inline-block; width:12px; height:12px; border-radius:50%;
                    background:#FF5564; margin-right:6px; vertical-align:middle;"></span>Lost</div>
        <div><span style="display:inline-block; width:12px; height:12px; border-radius:50%;
                    background:#3FB977; margin-right:6px; vertical-align:middle;"></span>Found</div>
        <div><span style="display:inline-block; width:12px; height:12px; border-radius:50%;
                    background:#D29922; margin-right:6px; vertical-align:middle;"></span>Matched</div>
        <div><span style="display:inline-block; width:12px; height:12px; border-radius:50%;
                    background:#586069; margin-right:6px; vertical-align:middle;"></span>Claimed/Resolved</div>
    </div>
    """
    from branca.element import MacroElement, Template
    legend = MacroElement()
    legend._template = Template(f"""{{% macro html(this, kwargs) %}}{legend_html}{{% endmacro %}}""")
    m.get_root().html.add_child(legend)

    # Layer 4 — Layer control
    folium.LayerControl().add_to(m)

    return m


def generate_and_open(records: list, filter_type: str = "all") -> None:
    # CT: Decomposition — build, save, open browser
    os.makedirs(os.path.dirname(MAP_HTML_PATH), exist_ok=True)
    m = build_map(records, filter_type)
    m.save(MAP_HTML_PATH)
    webbrowser.open(os.path.abspath(MAP_HTML_PATH))


def generate_only(records: list, filter_type: str = "all") -> None:
    """Same as generate_and_open but no browser open. Called silently on data change."""
    os.makedirs(os.path.dirname(MAP_HTML_PATH), exist_ok=True)
    m = build_map(records, filter_type)
    m.save(MAP_HTML_PATH)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from database import get_sample_data
    records = get_sample_data()
    generate_and_open(records)
    print("Map generated and opened in browser.")
