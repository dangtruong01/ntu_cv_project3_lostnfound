# NTU Campus Lost & Found Management System (v2)

**CV1014 Introduction to Computational Thinking — Mini Project**
**Nanyang Technological University, AY2025/26 Semester 2**


## 1. Project Overview

The NTU Campus Lost & Found Management System v2 is a desktop application that helps the NTU community report, track, and recover lost items across campus. It features a **dark-themed Pygame desktop interface** with a full-screen interactive map backdrop, floating overlay panels, and an **interactive Folium web map** for detailed geographic exploration.

This version is a visual and functional evolution of the original system, rebuilt with a dark terminal-inspired aesthetic, a map-first layout design, and enhanced matching algorithms that leverage GPS proximity data.

### Key Capabilities

- **Report lost or found items** with details (category, building, description, contact)
- **Browse and search** all reports with real-time filtering by type, category, building, and status
- **Enhanced matching engine** that pairs lost items with found items using weighted multi-criteria scoring with GPS proximity bonus and stop-word-filtered text comparison
- **Full-screen campus map** with live pulsing report dots overlaid on a dark-tinted satellite view
- **Interactive browser map** (Folium) with dark CartoDB tiles, styled popups, and color-coded pins
- **Live statistics dashboard** with 2x2 metric cards, match rate bar, and hotspot analysis
- **Status workflow** tracking items from Open through Matched, Claimed, to Resolved
- **Floating overlay panels** — semi-transparent UI panels over the map for a modern, immersive look

### Technology Stack

| Component | Technology |
|-----------|-----------|
| Desktop UI | Python 3.10+, Pygame 2.x |
| Interactive Map | Folium (Leaflet.js), CartoDB dark_matter tiles |
| Static Map Preview | Pre-rendered PNG from CartoDB Positron tiles (dark-tinted at runtime) |
| Data Persistence | JSON file storage |
| Typography | Monospace (Consolas with fallback chain) |
| Visual Theme | Dark mode — near-black background, electric blue accent |


## 2. System Architecture

### 2.1 High-Level Architecture

```
+------------------------------------------------------------------+
|                        main.py (Game Loop)                        |
|  - State management    - Event handling    - Frame rendering      |
+-------+------------------+------------------+--------------------+
        |                  |                  |
   +----v----+     +-------v-------+    +-----v------+
   | ui.py   |     | algorithms.py |    | database.py|
   | Pygame  |     | Search/Match  |    | CRUD/JSON  |
   | panels  |     | Filter/Sort   |    | persistence|
   +----+----+     +-------+-------+    +-----+------+
        |                  |                  |
        |          +-------v-------+          |
        +--------->|  constants.py |<---------+
        |          | Colors/Layout |
        |          | Buildings/GPS |
        |          +---------------+
        |
   +----v-----------+       +-------------------+
   | map_generator.py|       | generate_map_png.py|
   | Folium HTML map |       | Static tile map   |
   +-----------------+       +-------------------+
        |                           |
   data/map.html              assets/map.png
   (interactive, dark)        (Pygame backdrop)
```

### 2.2 Module Responsibilities

| Module | Lines | Purpose |
|--------|-------|---------|
| `main.py` | 606 | Entry point, Pygame game loop, state management, event routing |
| `database.py` | 275 | Data structures, CRUD operations, JSON persistence, sample data, activity summary |
| `algorithms.py` | 295 | Search, sort, filter, enhanced match scoring, proximity bonus, statistics |
| `ui.py` | 955 | All Pygame UI components — 9 classes, overlay panel drawing functions |
| `map_generator.py` | 208 | Folium map builder — dark-themed interactive HTML map |
| `constants.py` | 150 | Colors, layout dimensions, 57 building GPS entries, categories |
| `generate_map_png.py` | 106 | Downloads and stitches map tiles into static PNG |
| **Total** | **2,595** | **80 functions, 9 classes** |

### 2.3 Data Flow

```
User Action                  System Response
-----------                  ---------------

[Add Report] ──────> add_record() ──> save_records() ──> records.json
                          |
                          v
                    auto_match_all() ──> compute_match_score()
                          |                     |
                          v                     v
                    Update matched         Jaccard similarity (stop-word filtered)
                    record pairs           + building proximity (haversine)
                          |                + date decay + detail bonus
                          v
                    generate_only() ──> data/map.html (regenerated)
                          |
                          v
                    get_stats() ──> Dashboard + top bar updated

[Click Map] ───────> generate_and_open() ──> webbrowser.open(map.html)

[Search/Filter] ──> search_records() ──> filter_records() ──> sort_records()
                                                                    |
                                                                    v
                                                             ScrollList updated
```


## 3. File Structure

```
lost_and_found_v2/
|
|-- main.py                  # Entry point, game loop, state management
|-- database.py              # Item records, CRUD, JSON persistence
|-- algorithms.py            # Search, sort, filter, enhanced matching engine
|-- ui.py                    # All Pygame UI components and overlay panels
|-- map_generator.py         # Folium dark-themed interactive map builder
|-- generate_map_png.py      # Static map tile downloader/stitcher
|-- constants.py             # Shared configuration, dark palette, campus data
|
|-- data/
|   |-- records.json         # Persisted reports (auto-created)
|   |-- map.html             # Generated Folium map (auto-regenerated)
|
|-- assets/
|   |-- map.png              # Static campus map (CartoDB tiles)
|
|-- requirements.txt         # pygame, folium
|-- CLAUDE.md                # Project specification
|-- report.md                # This report
```


## 4. Database Design

### 4.1 Record Schema

Each lost/found report is stored as a JSON object with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | int | Auto-incremented unique identifier |
| `type` | string | `"lost"` or `"found"` |
| `category` | string | One of 8 categories (see below) |
| `title` | string | Brief item description |
| `description` | string | Detailed description |
| `building_id` | string | Building identifier (e.g. `"CCDS"`, `"LIB"`) |
| `location_detail` | string | Specific location within building |
| `date_reported` | string | `"YYYY-MM-DD"` format |
| `time_reported` | string | `"HH:MM"` format |
| `reporter_name` | string | Name of person reporting |
| `contact` | string | Email or phone number |
| `status` | string | `"open"`, `"matched"`, `"claimed"`, or `"resolved"` |
| `matched_id` | int/null | ID of the matched counterpart record |

### 4.2 Categories

```
Electronics | Cards & IDs | Keys      | Bags
Clothing    | Stationery  | Sports    | Others
```

### 4.3 Status Lifecycle

```
  +--------+     auto_match_all()     +---------+     user action     +---------+
  |  OPEN  | ──────────────────────>  | MATCHED | ─────────────────>  | CLAIMED |
  +--------+   score >= 0.65         +---------+   "Mark Claimed"    +---------+
       |                                                                   |
       |            direct resolution                                      v
       +─────────────────────────────────────────────────────────>  +----------+
                    "Mark Resolved"                                 | RESOLVED |
                                                                   +----------+
```

- **Open**: Initial state — item is reported but not yet paired
- **Matched**: Algorithm found a likely lost-found pair (score >= 65%)
- **Claimed**: Owner has come forward to claim the item
- **Resolved**: Item returned or case closed

### 4.4 Persistence

Data is stored in `data/records.json` as a JSON array. The file is:

- **Auto-created** on first run with 18 sample records if no file exists
- **Auto-saved** on every data change (add, update, match)
- **Loaded** on startup

### 4.5 Additional Database Functions

| Function | Purpose |
|----------|---------|
| `get_records_by_building(records, building_id)` | Filters records by building for location-based queries |
| `get_activity_summary(records)` | Groups records by date for a timeline overview — returns per-day counts and active day totals |

### 4.6 Sample Data

The system ships with 18 pre-built records covering:

- 6 open lost items (Sony headphones, EZ-Link card, Toyota car key, North Face sling bag, iPad Air, Uniqlo jacket)
- 5 open found items (Sony headphones, EZ-Link card, car key fob, Wilson tennis racket, Parker pen)
- 4 matched records (2 pairs: JBL speaker at Hall 4, canvas tote bag at ADM)
- 3 claimed/resolved records (HP laptop charger at EEE, cat-print umbrella at North Spine Food Court)

Buildings used span the full campus: SSFOOD, JW5, MAE, HIVE, WKWSCI, LIB, CEE, SRC, SSS, HALL4, ADM, EEE, NSFOOD.


## 5. Algorithms

### 5.1 Search — `search_records()`

Case-insensitive substring matching across 6 fields simultaneously:

- `title`, `description`, `building_id`, `location_detail`, `category`, `reporter_name`

Returns all records where the query appears in any field. Empty query returns all records.

### 5.2 Filter — `filter_records()`

Applies multiple independent filter criteria:

```
filters = {
    "type":        "lost" | "found" | "all",
    "category":    "Electronics" | ... | None,
    "building_id": "CCDS" | ... | None,
    "status":      "open" | "matched" | "claimed" | "all",
    "date_from":   "YYYY-MM-DD" | None,
    "date_to":     "YYYY-MM-DD" | None,
}
```

Each filter is applied sequentially — only records passing all criteria are returned.

### 5.3 Sort — `sort_records()`

Five sort modes:

| Mode | Sort Key |
|------|----------|
| `date_desc` | Date + time, newest first (default) |
| `date_asc` | Date + time, oldest first |
| `category` | Alphabetical by category |
| `building` | Alphabetical by building ID |
| `status` | By lifecycle stage: open, matched, claimed, resolved |

### 5.4 Match Scoring — `compute_match_score()`

The core matching algorithm uses **enhanced weighted multi-criteria scoring** to determine how likely a lost item matches a found item. This version adds GPS proximity analysis, stop-word filtering, and a description detail bonus compared to the base algorithm.

```
Score Breakdown (0.0 to 1.0):
+---------------------------------------------------+--------+
| Criterion                                         | Weight |
+---------------------------------------------------+--------+
| Same category                                     |  0.25  |
| Same building (exact match)                       |  0.15  |
| GPS proximity bonus (haversine, <500m)            |  0.10  |
| Title keyword overlap (Jaccard, stop-word filter) |  0.25  |
| Description keyword overlap (Jaccard, filtered)   |  0.10  |
| Date proximity (<=3 days=full, 14 days=zero)      |  0.10  |
| Description detail bonus (>=10 words)             |  0.05  |
+---------------------------------------------------+--------+
                                              Total:    1.00
```

#### 5.4.1 Stop-Word Filtering — `_strip_stopwords()`

Before computing Jaccard similarity, common English stop words are removed from text fields. This improves match accuracy by filtering noise words like "a", "the", "my", "was", "in", "at", etc. (38 stop words total).

Example: `"Lost my AirPods Pro in a white case"` becomes `"lost airpods pro white case"` — removing 4 noise words that would dilute the similarity score.

#### 5.4.2 GPS Proximity Bonus — `_compute_proximity_bonus()`

Uses the `haversine()` function to calculate real-world distance between two buildings:

```
Proximity bonus:
  Same building OR < 100m apart:  1.0 (full bonus)
  100m to 500m:                   Linear decay from 1.0 to 0.0
  > 500m:                         0.0 (no bonus)
```

This means items lost at the Library and found at nearby North Spine (approx 200m) still receive a partial proximity score, even though the building IDs differ.

#### 5.4.3 Jaccard Similarity

```
Jaccard(A, B) = |A intersection B| / |A union B|

where A and B are sets of lowercase words (after stop-word removal).
```

#### 5.4.4 Date Proximity

Linear decay model:
- 0-3 days apart: full 0.10 score
- 3-14 days: linearly decays from 0.10 to 0.00
- 14+ days: 0.00

#### 5.4.5 Description Detail Bonus

Reports with longer descriptions are more reliable for matching:
- 10+ words in average description length: +0.05
- 5-9 words: +0.025
- <5 words: +0.00

#### 5.4.6 Constraints

- Returns 0.0 if both records are the same type (lost-lost or found-found)
- Only compares across types (lost vs. found)
- Final score is capped at 1.0

### 5.5 Auto-Matching — `auto_match_all()`

Runs on startup and after every data change:

```
For each OPEN record:
    Find all opposite-type records with score >= 0.65
    If a match exists AND the best match is also OPEN:
        Set both records' status to "matched"
        Link them via matched_id
```

Does not overwrite records already in claimed/resolved state.

### 5.6 Match Suggestions — `find_matches()`

Returns the top matches for any selected record with a lower threshold (0.35) for display purposes. Shows up to 3 suggestions in the detail panel with gradient score bars.

### 5.7 Haversine Distance — `haversine()`

Calculates the great-circle distance between two GPS points in meters:

```
d = 2R * arcsin(sqrt(sin^2((lat2-lat1)/2) + cos(lat1)*cos(lat2)*sin^2((lon2-lon1)/2)))

where R = 6,371,000 meters (Earth's radius)
```

Used by `_compute_proximity_bonus()` to determine how close two buildings are physically.

### 5.8 Recent Activity — `get_recent_activity()`

Analyses temporal patterns in report data:

| Output Field | Description |
|-------------|-------------|
| `recent_count` | Number of reports in the last N days |
| `trend_pct` | Percentage change vs. previous period |
| `trend_dir` | "up", "down", or "flat" |
| `by_day` | Dict mapping dates to report counts |
| `busiest_day` | Date with the most reports |

### 5.9 Statistics — `get_stats()`

Computes live dashboard metrics:

| Metric | Calculation |
|--------|-------------|
| Total records | Count of all records |
| Lost open | Records where type="lost" AND status="open" |
| Found open | Records where type="found" AND status="open" |
| Matched | Records where status="matched" |
| Resolved | Records where status in ("claimed", "resolved") |
| Match rate | (matched / total) * 100% |
| Top building | Building with most reports |
| Top category | Category with most reports |


## 6. User Interface (Pygame)

### 6.1 Visual Theme

The UI uses a **dark terminal-inspired aesthetic** throughout:

- **Background**: Near-black (`#0D1117`) — GitHub dark tone
- **Accent**: Electric blue (`#58A6FF`) — primary interactive color
- **Typography**: Monospace (Consolas) at all sizes — defining character of the theme
- **Corners**: Square (0px border-radius) on all buttons, cards, badges — terminal feel
- **Panels**: Semi-transparent overlays (`rgba(13,17,23,220)`) floating over the map
- **Semantic colors**: Bright red (`#FF5564`) for lost, green (`#3FB977`) for found, gold (`#D29922`) for matched

### 6.2 Layout — Map-First with Floating Overlays

Unlike a traditional 3-column panel layout, this version uses a **full-screen map backdrop** with floating overlay panels:

```
+----------------------------------------------------------------------+
| NTU LOST & FOUND         * 6 lost  * 5 found  * 4 matched  [+ADD]   |
+------+-------------------------------------------------------+-------+
|      |                                                       |       |
| LEFT |          FULL-SCREEN DARK-TINTED MAP                  | RIGHT |
| 300px|          (assets/map.png covers entire                | 320px |
|      |           viewport with live pulsing dots)            |       |
| Semi-|                                                       | Semi- |
| trans|    Clicking exposed map area opens                    | trans |
| over-|    interactive Folium map in browser                  | over- |
| lay  |                                                       | lay   |
|      |                                                       |       |
| Detail   Blue border on inner edges                         | Browse |
| Panel    marks the panel boundaries                         | Panel  |
| or       against the map                                    |        |
| Stats                                                       | Search |
| Dash-                                                       | Filter |
| board                                                       | Sort   |
|      |                                                       | Cards  |
+------+-------------------------------------------------------+-------+
```

**Draw order** (back to front):
1. Full-screen map (background layer)
2. Top bar (solid, overlays map top edge)
3. Right panel overlay + browse/filter components
4. Left panel overlay + detail/stats content

### 6.3 Top Bar

- Solid dark background (`PANEL_BG`) with blue 1px underline
- Left: "NTU LOST & FOUND" in bold monospace
- Center-right: Live stats counters with colored dots (lost/found/matched)
- Far right: **Toggle button** that switches between:
  - `[ + ADD REPORT ]` (blue fill) — when in browse mode
  - `[ < BROWSE ]` (outlined) — when in add report mode

### 6.4 UI Components (9 classes)

| Component | Description |
|-----------|-------------|
| `TextInput` | Single-line input with dark bg, blue focus border, monospace cursor |
| `MultilineInput` | Multi-line text area with word-wrap and subtle line separators |
| `Button` | Three styles: primary (blue fill), secondary (border), danger (red) — all square corners |
| `PillToggle` | Flat rectangular tabs with blue bottom-border underline on selected |
| `Dropdown` | Dark bg with chevron indicator, blue left accent on selected item in overlay |
| `ChipGroup` | Single-select square chips with blue highlight on selection |
| `Badge` | Square colored labels for type/category/status |
| `ScoreBar` | Gradient fill bar (red->gold->green) with percentage label |
| `ScrollList` | Thin 3px scrollbar (blue thumb on dark track), clipped rendering |

### 6.5 Right Panel — Browse (Sectioned Filter Layout)

The browse panel uses labeled sections to clearly separate each filter group:

```
Search...
────────────────────────
SORT & LOCATION
[Date (New) v] [All Buildings v]
────────────────────────
TYPE
[All] [Lost] [Found]
────────────────────────
STATUS
[All] [Open] [Matched]
────────────────────────
CATEGORY
[Electronics] [Cards & IDs] [Keys] ...
════════════════════════
> 6 results
+-- Report Card --------+
|  [LOST] [Electronics]  |
|  Black Sony WH-1000XM5 |
|  SS Food Court . 1d    |
+------------------------+
|  (scrollable list)     |
```

Each section has an uppercase monospace label in `TEXT_DIM`. Sort and building dropdowns share a row (side-by-side, half-width each). A divider line separates filters from the results list.

Report cards display:
- 3px left color border (red=lost, green=found, gold=matched)
- Type and category badges (square)
- Title in bold monospace
- Building short name + relative time (e.g. "2d", "1w", "today")

### 6.6 Right Panel — Add Report

Accessed via the `[ + ADD REPORT ]` button in the top bar. Form with validation:

1. Type toggle (LOST / FOUND)
2. Category dropdown — with `// CATEGORY` section label in blue
3. Title input — `// TITLE`
4. Description multiline — `// DESCRIPTION`
5. Building dropdown (full names) — `// BUILDING`
6. Location detail — `// LOCATION DETAIL`
7. Reporter name — `// YOUR NAME`
8. Contact input — `// CONTACT`
9. `[ SUBMIT REPORT ]` button (full-width, blue)

All fields except description and location detail are required. Error messages appear in red below each invalid field.

### 6.7 Left Panel — Detail View

When a report card is selected, the left floating overlay shows:

- Semi-transparent header with type and category badges
- Title in bold monospace
- `// LOCATION` section — building name + location detail
- Date and time reported
- `// DESCRIPTION` section — word-wrapped text
- `// CONTACT` section — contact info in blue
- Status badge
- `[ MARK CLAIMED ]` and `[ MARK RESOLVED ]` buttons
- `// POSSIBLE MATCHES` — top 3 matches with gradient score bars and `View` buttons

### 6.8 Left Panel — Stats Dashboard

When nothing is selected, the left panel shows:

- `// DASHBOARD` header in blue
- 2x2 grid of stat cards (semi-transparent dark bg):
  - Lost Open (red), Found Open (green), Matched (gold), Resolved (gray)
- `// TOP LOCATION` — building with most reports
- `// TOP CATEGORY` — most common item category
- `// MATCH RATE` — percentage + gradient score bar

### 6.9 Scaling and Fullscreen

- All rendering happens on a fixed **1280x720** surface
- The surface is **scaled proportionally** (with letterboxing) to fit any window size
- Mouse coordinates are automatically remapped to the render surface
- **F11** or **Alt+Enter** toggles fullscreen


## 7. Map System

### 7.1 Static Map (Pygame Background)

Generated by `generate_map_png.py`:
1. Calculates which CartoDB Positron tiles cover the full NTU campus bounds (including North Hill and Graduate Halls)
2. Downloads 42 tiles (6x7 grid at zoom level 16) from CartoDB CDN
3. Stitches tiles into a single image using Pillow
4. Crops to campus bounds with padding
5. Saves as `assets/map.png`

At runtime, the Pygame app:
1. Loads `map.png` and applies a **dark tint overlay** (55% opacity dark layer) to match the dark theme
2. Scales the image to **cover the entire viewport** (crop-to-fill, no letterboxing)
3. Overlays **live pulsing colored dots** at GPS-mapped building positions
4. Hovering over exposed map area (between panels) shows a blue overlay with "Click map to open in browser"
5. Clicking opens the full interactive Folium map

### 7.2 Interactive Map (Folium HTML)

Generated by `map_generator.py` using Folium (Python wrapper for Leaflet.js):

**Base Map**: **CartoDB dark_matter** tiles (dark themed) centered on NTU at zoom 16. This contrasts with the original version's light CartoDB Positron tiles and matches the app's dark aesthetic.

**Building Labels**: Dark semi-transparent chips (`rgba(13,17,23,0.85)`) with blue borders and blue text showing the short building name. Monospace font. Hovering shows the full official name. Toggleable via layer control.

**Report Pins**: Large colored circle markers (radius 12) with white borders:
- Red (#FF5564) = Lost items
- Green (#3FB977) = Found items
- Gold (#D29922) = Matched items
- Grey (#586069) = Claimed/Resolved items

Multiple reports at the same building are offset in a **spiral pattern** (golden angle) to prevent stacking.

**Popups**: Dark-themed HTML popups with:
- Dark background (`#161B22`) with border (`#30363D`)
- Type badge, category badge
- Title in bold white
- Building name + location detail in secondary text
- Date and time
- Reporter name + contact in blue
- Status badge
- All text in Consolas monospace

**Legend**: Fixed bottom-left panel with dark background (`rgba(13,17,23,0.9)`), white text, border, showing the color key for Lost/Found/Matched/Claimed.

**Layer Control**: Toggle building labels and report pins on/off.

The map is **auto-regenerated** on every data change and on startup.

### 7.3 NTU Building Data

57 buildings with verified GPS coordinates sourced from the **MazeMap API** (campus ID 2123), which powers the official NTU campus map at maps.ntu.edu.sg.

#### Schools and Colleges (17)

| ID | Full Name |
|----|-----------|
| NBS | Nanyang Business School |
| CCDS | College of Computing and Data Science |
| CCEB | School of Chemistry, Chemical Engineering and Biotechnology |
| CEE | School of Civil and Environmental Engineering |
| MAE | School of Mechanical and Aerospace Engineering |
| EEE | School of Electrical and Electronic Engineering |
| MSE | School of Materials Science and Engineering |
| ADM | School of Art, Design and Media |
| SSS | School of Social Sciences |
| SOH | School of Humanities |
| WKWSCI | Wee Kim Wee School of Communication and Information |
| LKC | Lee Kong Chian School of Medicine |
| SBS | School of Biological Sciences |
| SPMS | School of Physical and Mathematical Sciences |
| ASE | Asian School of the Environment |
| NIE | National Institute of Education |
| RSIS | S. Rajaratnam School of International Studies |

#### Campus Landmarks (8)

| ID | Full Name |
|----|-----------|
| HIVE | The Hive |
| NSPINE | North Spine |
| SSPINE | South Spine |
| LIB | Lee Wee Nam Library |
| ADMIN | Administration Building |
| NYAUD | Nanyang Auditorium |
| CHC | Chinese Heritage Centre |
| YUNNAN | Yunnan Garden |

#### Food, Sports, Health, Transport (7)

| ID | Full Name |
|----|-----------|
| NSFOOD | North Spine Food Court (Koufu) |
| SSFOOD | South Spine Food Court (Fine Food) |
| SRC | Sports and Recreation Centre |
| WAVE | The Wave |
| UHS | University Health Service (Raffles Medical) |
| JW4 | JW4 MRT Station (North Spine) |
| JW5 | JW5 MRT Station (Pioneer / Nanyang Link) |

#### Halls of Residence — Numbered (16)

| ID | Name |
|----|------|
| HALL1 — HALL16 | Hall 1 through Hall 16 (individual entries with unique GPS coordinates) |

#### Halls of Residence — Named (9)

| ID | Full Name |
|----|-----------|
| PIONEER | Pioneer Hall |
| CRESCENT | Crescent Hall |
| BINJAI | Binjai Hall |
| TANJONG | Tanjong Hall |
| BANYAN | Banyan Hall |
| SARACA | Saraca Hall |
| TAMARIND | Tamarind Hall |
| GHALL1 | Graduate Hall 1 |
| GHALL2 | Graduate Hall 2 |


## 8. Computational Thinking (CT) Aspects

The project demonstrates four pillars of Computational Thinking, tagged with `# CT:` comments throughout the code:

### 8.1 Abstraction

| Location | What is abstracted |
|----------|--------------------|
| `database.py: load_records()` | File I/O details hidden behind clean function interface |
| `database.py: save_records()` | Directory creation and JSON serialization |
| `database.py: get_records_by_building()` | Location-based filtering behind a single call |
| `map_generator.py: build_map()` | Entire Folium map creation (tiles, pins, popups, legend) behind one function |
| `ui.py: TextInput, Button, etc.` | Each UI component encapsulates its own state, events, and drawing |
| `ui.py: draw_center_panel()` | Full-screen map loading, dark tinting, GPS dot overlay — one call |
| `ui.py: _load_map_image()` | Image loading with dark tint caching hidden from caller |

### 8.2 Decomposition

| Location | What is decomposed |
|----------|--------------------|
| `database.py: add_record()` | Record creation separated from storage |
| `database.py: get_activity_summary()` | Temporal analysis separated from display |
| `algorithms.py: filter_records()` | Each filter criterion is an independent check |
| `algorithms.py: _strip_stopwords()` | Text preprocessing separated from similarity calculation |
| `algorithms.py: _compute_proximity_bonus()` | GPS distance calculation separated from match scoring |
| `map_generator.py: generate_and_open()` | Build, save, and open are separate steps |
| `main.py: dirty-check block` | State update pipeline: match, save, regenerate, recompute |
| Module split | Each file handles one concern: data, algorithms, UI, map |

### 8.3 Pattern Recognition

| Location | What pattern is recognized |
|----------|---------------------------|
| `algorithms.py: search_records()` | Reusable substring search across multiple fields |
| `algorithms.py: auto_match_all()` | Systematic application of matching across all open records |
| `algorithms.py: get_recent_activity()` | Temporal patterns in report frequency |
| `algorithms.py: _strip_stopwords()` | Common noise words that reduce matching accuracy |
| `ui.py: render_report_card()` | Consistent card rendering pattern for any record |
| `constants.py: NTU_BUILDINGS` | Uniform structure for all building data |

### 8.4 Algorithm Design

| Location | Algorithm |
|----------|-----------|
| `algorithms.py: compute_match_score()` | Enhanced weighted multi-criteria scoring (Jaccard + proximity + date decay + detail bonus) |
| `algorithms.py: _compute_proximity_bonus()` | GPS-based proximity scoring using haversine distance with linear decay |
| `algorithms.py: _strip_stopwords()` | Text normalization for improved keyword matching |
| `algorithms.py: sort_records()` | Multi-key sorting with custom orderings |
| `algorithms.py: haversine()` | Great-circle distance between GPS coordinates |
| `algorithms.py: find_matches()` | Threshold-filtered ranked matching |
| `ui.py: _gps_to_pixel()` | GPS coordinate to screen pixel projection |
| `ui.py: _time_ago()` | Date-to-relative-time conversion |
| `ui.py: ScoreBar` | Gradient color interpolation (red -> gold -> green) |


## 9. How to Run

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
pip install pygame folium
```

### Generate Static Map (one-time)

```bash
python generate_map_png.py
```

This downloads CartoDB tiles and creates `assets/map.png`. Requires internet.

### Run the Application

```bash
python main.py
```

### Controls

| Action | How |
|--------|-----|
| Search | Type in the search box (right panel) |
| Filter | Use type pills, status pills, category chips, building/sort dropdowns |
| Select a report | Click a card in the right panel |
| View matches | Select a report — see left panel |
| Add a report | Click `[ + ADD REPORT ]` in top bar, fill form, submit |
| Open interactive map | Click the exposed map area between panels |
| Mark claimed/resolved | Select a report, click status buttons in left panel |
| Fullscreen | Press F11 or Alt+Enter |
| Exit | Close the window |


## 10. Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pygame` | 2.5.2+ | Desktop GUI framework |
| `folium` | 0.15.1+ | Interactive Leaflet.js map generation |
| `Pillow` | (any) | Static map tile stitching (generate_map_png.py only) |

Standard library modules used: `json`, `os`, `math`, `datetime`, `webbrowser`, `urllib`, `collections`.


*Generated for CV1014 Introduction to Computational Thinking, NTU AY2025/26 S2*
