# CLAUDE.md — NTU Campus Lost & Found Management System (v2)
# CV1014 Introduction to Computational Thinking — Mini Project
# NTU AY25S2

---

## IMPORTANT: READ THIS FIRST

This project is based on an existing working implementation at:
https://github.com/dangtruong01/ntu_cv_project2_lostnfound

**Clone and study that repo before writing any code.**

```bash
git clone https://github.com/dangtruong01/ntu_cv_project2_lostnfound reference/
```

The following modules must be **copied directly** from the reference repo with minimal changes:
- `algorithms.py` — copy verbatim, only change module header comment (member name)
- `database.py` — copy verbatim, only change module header comment
- `map_generator.py` — copy verbatim, only change module header comment
- `constants.py` — copy verbatim, then apply the color overrides listed below

The only module that must be **substantially rewritten** is `ui.py`.
`main.py` imports stay identical — the UI theme change is purely visual.

This approach is intentional: the logic is solid and tested. Your job is to deliver
a visually distinct product with a different aesthetic, not to reinvent the internals.

---

## PROJECT OVERVIEW

Same functional system as the reference:
- **Pygame desktop app** — browse, filter, add, manage lost/found reports
- **Folium HTML map** — opens in browser, real NTU campus tiles, colored pins
- **Smart matching algorithm** — auto-pairs lost and found items by score
- **JSON persistence** — records saved to `data/records.json`

What changes: **the entire visual identity of the Pygame UI.**

Reference repo uses: warm off-white (YC-style), orange accent, clean sans-serif

This version uses: **dark mode — deep navy/charcoal background, electric blue accent,
sharp monospaced typography, high-contrast cards, terminal-inspired aesthetic**

Think: NTU's own dark-themed student portal meets a hacker dashboard.

---

## TEAM & CONTRIBUTION SPLIT

Update the module header comments to reflect this team's members.

| Member | Module | Responsibility |
|---|---|---|
| [Member 1] | `database.py` | Copied + adapted from reference, owns data layer |
| [Member 2] | `algorithms.py` | Copied + adapted from reference, owns logic layer |
| [Member 3] | `ui.py` + `map_generator.py` | Full UI rewrite with new theme + map popup reskin |

`main.py` and `constants.py` — shared, all members comment their sections.

---

## FILE STRUCTURE

Identical to reference repo:

```
lost_and_found_v2/
│
├── main.py
├── database.py
├── algorithms.py
├── ui.py                    ← FULL REWRITE with new theme
├── map_generator.py         ← COPY + reskin popup HTML only
├── constants.py             ← COPY + override colors
│
├── data/
│   ├── records.json
│   └── map.html
│
├── assets/
│
├── requirements.txt
└── CLAUDE.md
```

---

## STEP 1 — constants.py

Copy `constants.py` from reference repo exactly, then **replace the color section only**
with this dark theme palette. Do not change layout constants, building data, categories,
or any other values.

```python
# === NEW COLOR PALETTE — Dark mode, electric blue accent ===

# Backgrounds
BG           = (13,  17,  23)    # near-black, GitHub dark tone
PANEL_BG     = (22,  27,  34)    # slightly lighter panel
SIDEBAR_BG   = (30,  35,  44)    # sidebar / cards
BORDER       = (48,  54,  61)    # subtle dark border
BORDER_LIGHT = (40,  46,  54)    # lighter border variant
CARD_BG      = (22,  27,  34)    # same as panel

# Electric blue accent
BLUE         = (88,  166, 255)   # electric blue — primary accent
BLUE_LIGHT   = (20,  40,  70)    # tinted blue background for hover/active
BLUE_DARK    = (56,  130, 220)   # darker blue for pressed state

# Semantic colors — keep same hex, just redefine for clarity
LOST_RED     = (255,  85, 100)   # brighter red for dark bg visibility
LOST_LIGHT   = (50,   20,  24)   # dark red tint background
FOUND_GREEN  = ( 63, 185, 119)   # bright green for dark bg
FOUND_LIGHT  = ( 15,  45,  28)   # dark green tint background
MATCHED_GOLD = (210, 153,  34)   # amber/gold
CLAIMED_GRAY = ( 88,  96, 107)   # muted gray

# Text
TEXT_DARK    = (230, 237, 243)   # near-white body text
TEXT_MID     = (139, 148, 158)   # secondary text
TEXT_DIM     = ( 88,  96, 107)   # placeholder / disabled
TEXT_LABEL   = (160, 170, 180)   # form labels
WHITE        = (255, 255, 255)
BLACK        = (  0,   0,   0)

# Keep this alias so ui.py can use ORANGE references if needed for map button only
ORANGE       = BLUE              # remap orange → blue in this theme
ORANGE_LIGHT = BLUE_LIGHT
ORANGE_DARK  = BLUE_DARK
```

All other constants (SCREEN_WIDTH, panels, buildings, categories, etc.) stay identical to reference.

---

## STEP 2 — database.py

Copy from reference repo verbatim. Change only:
1. Module header docstring — replace "Member 1's module" with this team's member name
2. No functional changes whatsoever

---

## STEP 3 — algorithms.py

Copy from reference repo verbatim. Change only:
1. Module header docstring — replace member name
2. No functional changes whatsoever

Run the test block to confirm it still passes:
```bash
python algorithms.py
```
Expected output identical to reference repo.

---

## STEP 4 — map_generator.py

Copy from reference repo. Change only:

1. Module header docstring — member name
2. `building_chip_html()` — update colors to match dark theme:
   - border: `#58A6FF` (blue) instead of `#FF6600`
   - text color: `#58A6FF`
   - background: `rgba(13,17,23,0.85)` (dark, semi-transparent)

3. `make_popup_html()` — reskin the popup to match dark theme:
   - Background: `#161B22`
   - Text: `#E6EDF3`
   - Border: `1px solid #30363D`
   - Lost badge: `#FF5564` background
   - Found badge: `#3FB977` background
   - Contact color: `#58A6FF`
   - Status badge colors updated accordingly

4. In `build_map()`, update the legend HTML colors to match:
   - Lost dot: `#FF5564`
   - Found dot: `#3FB977`
   - Matched dot: `#D29922`
   - Legend container: dark bg `rgba(13,17,23,0.9)`, white text

5. In `build_map()`, update `color_map` to use new hex values:
```python
color_map = {
    "open_lost":  "#FF5564",
    "open_found": "#3FB977",
    "matched":    "#D29922",
    "claimed":    "#586069",
    "resolved":   "#586069",
}
```

No other changes to map_generator.py.

---

## STEP 5 — ui.py (FULL REWRITE)

This is the only module that must be written from scratch.
The reference ui.py provides the exact component API — your ui.py must export
the **same function and class names** so main.py imports work unchanged.

### Required exports (must match reference exactly)
```python
# Classes
TextInput
MultilineInput
Button
PillToggle
Dropdown
ChipGroup
Badge
ScoreBar
ScrollList

# Functions
draw_top_bar(surface, state, fonts)
render_report_card(surface, record, rect, selected, fonts)
draw_center_panel(surface, state, fonts, open_map_btn)
draw_detail_panel(surface, state, records, fonts, components)
draw_stats_dashboard(surface, stats, rect, fonts)
```

Study the reference ui.py carefully for each component's method signatures,
event handling patterns, and what arguments each draw function receives.
Your implementations must accept the same arguments and produce the same
side-effects (updating state, returning values where reference does).

### New visual theme: Dark mode terminal aesthetic

**Typography:**
- Primary font: `pygame.font.SysFont("consolas", size)` — monospaced
- Fallback chain: `["consolas", "couriernew", "dejavusansmono", "monospace"]`
- Use `pygame.font.SysFont(fallback_chain[0], size)` with try/except for each
- All text is monospaced — this is the defining character of the theme

**Component visual specs:**

#### TextInput
- Background: `SIDEBAR_BG` when inactive, `PANEL_BG` when active
- Border: `BORDER` when inactive, `BLUE` (2px) when active
- Border radius: 3px (sharper than reference's 4px)
- Text color: `TEXT_DARK`
- Placeholder: `TEXT_DIM`
- Cursor: `BLUE`, blinking
- Left padding: 10px

#### MultilineInput
- Same border/focus behavior as TextInput
- Visible line count: 3
- Subtle horizontal rule between lines using `BORDER` color

#### Button (styles: "primary", "secondary", "danger")
- primary: `BLUE` fill, `TEXT_DARK` text, no border radius (square corners)
- secondary: transparent fill, `BORDER` border (1px), `TEXT_MID` text
  → hover: `BORDER_LIGHT` border, `TEXT_DARK` text
- danger: `LOST_RED` fill, `WHITE` text
- All buttons: no border radius (0px) — sharp corners, terminal feel
- Hover state: draw a 1px `BLUE` top border on primary buttons (underline effect)
- Font: bold monospace, 12px

#### PillToggle
- Not actually "pill" shaped in this theme — use sharp rectangular tabs
- Selected: `BLUE` bottom border (2px underline), `BLUE` text, `BLUE_LIGHT` background
- Unselected: `BORDER` bottom border, `TEXT_DIM` text, transparent background
- No border radius — flat tabs, like a terminal tab bar

#### Dropdown
- Background: `SIDEBAR_BG`, border: `BORDER`
- Open state: border becomes `BLUE`
- Options list: `PANEL_BG` background, items highlighted with `BLUE_LIGHT` on hover
- Selected item shown with `BLUE` left accent bar (2px)
- Chevron indicator: `▾` / `▴` in `TEXT_DIM`

#### ChipGroup
- Chip background: `SIDEBAR_BG`, border: `BORDER`
- Selected: `BLUE_LIGHT` background, `BLUE` border, `BLUE` text
- Unselected: `TEXT_DIM` text
- No border radius — square chips

#### ScrollList
- Scrollbar: thin (3px), `BORDER` track, `BLUE` thumb
- Clip rendering to rect bounds

#### Badge
- Shapes: no border radius (square)
- Lost: `LOST_RED` bg, `WHITE` text
- Found: `FOUND_GREEN` bg, `WHITE` text
- Matched: `MATCHED_GOLD` bg, `BLACK` text
- Claimed/Resolved: `CLAIMED_GRAY` bg, `WHITE` text
- Category badges: `SIDEBAR_BG` bg, `TEXT_MID` text, `BORDER` border

#### ScoreBar
- Track: `SIDEBAR_BG`
- Fill: gradient from `LOST_RED` at 0% to `MATCHED_GOLD` at 50% to `FOUND_GREEN` at 100%
- Implement with three interpolated color stops based on score value

#### ReportCard
```
┌─ 2px left border (LOST_RED or FOUND_GREEN) ──────────────────────────┐
│ [LOST] [Electronics]                                    EEE  •  2d   │
│ Black AirPods Pro                                                      │
│ Lab S2-B2, tutorial room                                               │
└────────────────────────────────────────────────────────────────────────┘
```
- Background: `CARD_BG` unselected, `BLUE_LIGHT` selected
- Left border: 3px, `LOST_RED` for lost, `FOUND_GREEN` for found, `MATCHED_GOLD` for matched
- Title: 13px bold monospace, `TEXT_DARK`
- Meta row: 11px monospace, `TEXT_DIM`
- Building + age: right-aligned, `TEXT_DIM`, monospace
- Hover: `SIDEBAR_BG` background
- Bottom border: 1px `BORDER`

---

### Panel specs

#### draw_top_bar()
```
┌───────────────────────────────────────────────────────────────────────┐
│ ◈ NTU LOST & FOUND                  ● 24 lost  ● 18 found  ● 11 matched │
└───────────────────────────────────────────────────────────────────────┘
```
- Background: `PANEL_BG`, bottom border: `BLUE` (1px) — blue underline accent
- Logo: `◈` in `BLUE`, title in bold monospace `TEXT_DARK`
- Stats: colored dots (LOST_RED, FOUND_GREEN, MATCHED_GOLD) + monospace counts
- Height: `TOP_BAR_H` (48px)

#### Left panel — Browse tab
- Tab bar: flat rectangular tabs (PillToggle reskinned as tabs)
- Search box: full-width TextInput with `🔍` prefix label in `TEXT_DIM`
- Filter section headers: `TEXT_DIM`, 10px, uppercase, monospace e.g. `// TYPE`
- Type filter: PillToggle (ALL / LOST / FOUND)
- Category: ChipGroup
- Building: Dropdown
- Status: PillToggle (ALL / OPEN / MATCHED / CLAIMED)
- Sort: Dropdown
- Results count: `TEXT_DIM` monospace e.g. `> 6 results`
- ScrollList of ReportCards below

#### Left panel — Add Report tab
Same fields as reference, reskinned:
- Section labels: `// ITEM DETAILS`, `// LOCATION`, `// CONTACT` — `BLUE` color, monospace
- Form fields: TextInput, MultilineInput, Dropdown, PillToggle — all dark theme
- Submit button: full-width, primary style, label: `[ SUBMIT REPORT ]`
- Errors: `LOST_RED` text below each invalid field, monospace

#### Center panel — draw_center_panel()
Campus schematic + map button. Reskin:
- Campus schematic background: `(18, 24, 32)` — very dark navy
- Road lines: `(40, 50, 65)` — slightly lighter navy
- Building zone rects: various dark-tinted colors (dark blue, dark teal, dark green)
- Building labels: monospace, 8px, `TEXT_DIM`
- Campus boundary: `BORDER` outline
- Open Map button: full-width, primary style, centered
  Label: `[ 🗺  OPEN INTERACTIVE MAP ]`
  Style: `BLUE` background, bold monospace, square corners
- Subtitle: `TEXT_DIM`, small monospace: `> opens in browser · live data`
- Bottom stats bar:
  `LOST: 24  |  FOUND: 18  |  MATCHED: 11  |  RESOLVED: 3`
  Background: `PANEL_BG`, top border: `BORDER`, monospace `TEXT_DIM`

#### Right panel — detail view
When record selected:
- Header background: `SIDEBAR_BG`, bottom border: `BORDER`
- Type + category badges (square corners)
- Title: 16px bold monospace, `TEXT_DARK`
- Section headers: `// LOCATION`, `// DESCRIPTION`, `// CONTACT` in `BLUE`, 10px
- Field values: `TEXT_MID`, 12px monospace
- Contact: `BLUE` monospace
- Status badge (square)
- Action buttons: side by side
  - `[ MARK CLAIMED ]` — secondary style
  - `[ MARK RESOLVED ]` — secondary style
- Match suggestions section:
  - Header: `// POSSIBLE MATCHES` + count badge
  - Each match card: `CARD_BG` background, `BORDER` border, square corners
  - Score bar: gradient ScoreBar
  - `[ VIEW → ]` button: secondary style

When nothing selected — stats dashboard:
- 4 stat cards in 2x2 grid: `SIDEBAR_BG` bg, `BORDER` border, square
- Numbers: 24px bold monospace, colored (LOST_RED, FOUND_GREEN, MATCHED_GOLD, TEXT_DIM)
- Labels: 10px monospace `TEXT_DIM` uppercase
- Bottom: top building + top category in monospace
- Match rate: label + ScoreBar

---

## STEP 6 — main.py

Copy from reference repo verbatim. Change only:
1. Module header docstring — team member names
2. Font loading section — switch to monospace:
```python
fonts = {
    "title":   _load_font(20, bold=True),
    "heading": _load_font(14, bold=True),
    "normal":  _load_font(12),
    "bold":    _load_font(12, bold=True),
    "small":   _load_font(10),
}

def _load_font(size, bold=False):
    for name in ["consolas", "couriernew", "dejavusansmono", "monospace"]:
        try:
            return pygame.font.SysFont(name, size, bold=bold)
        except:
            continue
    return pygame.font.SysFont(None, size, bold=bold)
```
3. No other changes to main.py

---

## REQUIREMENTS

```
# requirements.txt
pygame==2.5.2
folium==0.15.1
```

Same as reference repo.

---

## BUILD ORDER

1. Copy reference repo into new project folder
2. `constants.py` — apply color overrides only
3. `map_generator.py` — apply color overrides to popup + legend HTML
4. Verify map still works: `python map_generator.py` → opens browser
5. `ui.py` — full rewrite with dark theme (largest task)
6. `main.py` — update font loader only
7. Run `python main.py` → fix any import or rendering issues

---

## VERIFICATION CHECKLIST

Before calling done, confirm all of these:

- [ ] `python algorithms.py` passes all tests (identical to reference output)
- [ ] `python map_generator.py` opens browser with dark-styled popups and legend
- [ ] App launches with dark background — no white/orange visible
- [ ] Browse tab: search, filter, sort all work correctly
- [ ] Add Report tab: form validates, submits, new card appears in list
- [ ] Clicking a card opens detail panel with match suggestions
- [ ] Mark Claimed / Resolved updates status immediately
- [ ] Open Map button opens Folium map in browser
- [ ] Stats dashboard shows when nothing selected
- [ ] All text is monospaced
- [ ] All corners are square (no border radius on buttons/cards)
- [ ] Blue accent (not orange) used consistently throughout

---

## DEMO SCRIPT (6 minutes — same flow as reference)

| Time | What to show |
|---|---|
| 0:00 | App opens — dark UI, stats visible, campus schematic |
| 0:30 | Click "Open Interactive Map" → browser, dark-styled popups |
| 1:00 | Browser: zoom in, click pin → dark popup with full details |
| 1:30 | Back in Pygame: search "AirPods" → monospace results filter |
| 2:00 | Filter Electronics + Lost → reopen map → filtered pins |
| 2:30 | Select report → right panel, match score bars, gradient colors |
| 3:00 | Add Report tab → fill form → submit |
| 3:30 | New pin appears after clicking Open Map |
| 4:00 | Click match suggestion View → jumps to matched record |
| 4:30 | Mark as Claimed → status badge updates |
| 5:00 | Deselect → stats dashboard with 2x2 grid cards |
| 5:30 | Code walkthrough: show matching algo + CT comments |

---

## CT ASPECTS — same placement as reference

| File | Function | Tag |
|---|---|---|
| `database.py` | `load_records()` | `# CT: Abstraction` |
| `database.py` | `add_record()` | `# CT: Decomposition` |
| `algorithms.py` | `search_records()` | `# CT: Pattern Recognition` |
| `algorithms.py` | `filter_records()` | `# CT: Decomposition` |
| `algorithms.py` | `compute_match_score()` | `# CT: Algorithm Design` |
| `algorithms.py` | `auto_match_all()` | `# CT: Pattern Recognition` |
| `map_generator.py` | `build_map()` | `# CT: Abstraction` |
| `map_generator.py` | `generate_and_open()` | `# CT: Decomposition` |
| `ui.py` | each component class | `# CT: Abstraction` |
| `main.py` | dirty-check block | `# CT: Decomposition` |