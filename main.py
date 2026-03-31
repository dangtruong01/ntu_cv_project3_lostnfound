"""
main.py — Entry point, Pygame game loop, state management
Shared integration work — all team members
"""

import pygame
import sys

from constants import *
from database import load_records, save_records, add_record, update_record, get_sample_data, get_by_id
from algorithms import search_records, filter_records, sort_records, find_matches, auto_match_all, get_stats
from map_generator import generate_and_open, generate_only
from ui import (
    TextInput, MultilineInput, Button, PillToggle, Dropdown, ChipGroup,
    Badge, ScoreBar, ScrollList,
    draw_top_bar, render_report_card, draw_center_panel, draw_detail_panel,
    draw_stats_dashboard,
)


def _load_font(size, bold=False):
    """Load monospace font with fallback chain."""
    for name in ["consolas", "couriernew", "dejavusansmono", "monospace"]:
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f:
                return f
        except Exception:
            continue
    return pygame.font.SysFont(None, size, bold=bold)


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    fullscreen = False

    # Fixed-size render surface — all UI draws to this, then scaled to window
    render_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

    # Fonts — monospace
    fonts = {
        "title": _load_font(20, bold=True),
        "heading": _load_font(14, bold=True),
        "normal": _load_font(12),
        "bold": _load_font(12, bold=True),
        "small": _load_font(10),
    }

    # === State ===
    state = {
        "records": [],
        "filtered": [],
        "selected": None,
        "active_tab": "browse",
        "form": {},
        "form_errors": {},
        "filters": {
            "type": "all", "category": None,
            "building_id": None, "status": "all",
            "date_from": None, "date_to": None,
        },
        "search_query": "",
        "sort_by": "date_desc",
        "dirty": False,
        "stats": {},
    }

    # Startup
    state["records"] = load_records()
    if not state["records"]:
        state["records"] = get_sample_data()
    state["records"] = auto_match_all(state["records"])
    save_records(state["records"])
    generate_only(state["records"])
    state["stats"] = get_stats(state["records"])
    state["filtered"] = sort_records(state["records"], state["sort_by"])

    # === Right Panel UI Components (Browse + Add Report) ===
    lx = LEFT_PANEL_W + CENTER_PANEL_W + 12
    ly_base = TOP_BAR_H + 10

    # Tab toggle kept for internal state only (not drawn — "Add Report" is in top bar)
    tab_toggle = PillToggle(lx, ly_base, ["Browse", "Add Report"], selected=0,
                            font=fonts["bold"], pill_w=90, pill_h=30)

    # -- Browse tab components -- sectioned filter layout
    y_cur = ly_base + 4
    pw = RIGHT_PANEL_W - 24  # panel content width
    panel_lx = LEFT_PANEL_W + CENTER_PANEL_W  # panel left edge (for full-width elements)

    # Search
    search_input = TextInput(lx, y_cur, pw, 30, "Search...", fonts["normal"])
    y_cur += 36

    # ── SORT & LOCATION section ──
    sort_section_y = y_cur
    y_cur += 14  # section label height
    half_w = (pw - 4) // 2
    sort_options = ["Date (New)", "Date (Old)", "Category", "Building", "Status"]
    sort_dropdown = Dropdown(lx, y_cur, half_w, 26,
                             sort_options, "Date (New)", fonts["small"])
    building_display = ["All Buildings"] + [b["short"] for b in NTU_BUILDINGS]
    building_dropdown = Dropdown(lx + half_w + 4, y_cur, half_w, 26,
                                 building_display, "All Buildings", fonts["small"])
    y_cur += 32

    # ── TYPE section ──
    type_section_y = y_cur
    y_cur += 14
    type_pills = PillToggle(lx, y_cur, ["All", "Lost", "Found"], selected=0,
                            font=fonts["small"], pill_w=60, pill_h=24)
    y_cur += 30

    # ── STATUS section ──
    status_section_y = y_cur
    y_cur += 14
    status_pills = PillToggle(lx, y_cur, ["All", "Open", "Matched"], selected=0,
                              font=fonts["small"], pill_w=62, pill_h=24)
    y_cur += 30

    # ── CATEGORY section ──
    category_section_y = y_cur
    y_cur += 14
    category_chips = ChipGroup(lx, y_cur, CATEGORIES, fonts["small"],
                               chip_h=22, max_w=pw)
    y_cur += category_chips.total_h + 4

    # ── Results divider ──
    results_count_y = y_cur
    y_cur += 18

    # Results list
    results_list = ScrollList(panel_lx, y_cur, RIGHT_PANEL_W, SCREEN_HEIGHT - y_cur, item_height=72)

    def card_renderer(surface, rect, item, selected):
        render_report_card(surface, rect, item, selected, fonts)

    results_list.set_items(state["filtered"], card_renderer)

    # -- Add Report tab components --
    fw = RIGHT_PANEL_W - 24
    fy = ly_base + 8

    form_type_toggle = PillToggle(lx, fy, ["LOST", "FOUND"], selected=0,
                                  font=fonts["bold"], pill_w=100, pill_h=32)
    fy += 40

    form_category_label_y = fy
    fy += 16
    form_category = Dropdown(lx, fy, fw, 28, CATEGORIES, "Category", fonts["small"])
    fy += 36

    form_title_label_y = fy
    fy += 16
    form_title = TextInput(lx, fy, fw, 30, "Item title", fonts["normal"])
    fy += 38

    form_desc_label_y = fy
    fy += 16
    form_desc = MultilineInput(lx, fy, fw, 60, "Description...", fonts["normal"])
    fy += 68

    form_building_label_y = fy
    fy += 16
    form_building = Dropdown(lx, fy, fw, 28,
                             [b["name"] for b in NTU_BUILDINGS], "Building", fonts["small"])
    fy += 36

    form_location_label_y = fy
    fy += 16
    form_location = TextInput(lx, fy, fw, 30, "Location detail", fonts["normal"])
    fy += 38

    form_name_label_y = fy
    fy += 16
    form_name = TextInput(lx, fy, fw, 30, "Your name", fonts["normal"])
    fy += 38

    form_contact_label_y = fy
    fy += 16
    form_contact = TextInput(lx, fy, fw, 30, "Email or phone", fonts["normal"])
    fy += 38

    form_submit = Button(lx, fy, fw, 36, "[ SUBMIT REPORT ]", "primary", fonts["bold"])

    form_fields = [form_title, form_desc, form_location, form_name, form_contact]
    form_dropdowns = [form_category, form_building]

    # -- Center panel (full-screen map) --
    map_area_rect = None
    add_report_btn_rect = None
    hover_map = False
    frame_count = 0

    # -- Left panel buttons (detail panel is now on the left) --
    rp_x = 12
    claim_btn = Button(rp_x, 0, 130, 30, "[ MARK CLAIMED ]", "secondary", fonts["small"])
    resolve_btn = Button(rp_x + 138, 0, 130, 30, "[ MARK RESOLVED ]", "secondary", fonts["small"])
    match_view_btns = []

    def recompute_filtered():
        """Recompute filtered list from current state."""
        result = state["records"]
        if state["search_query"]:
            result = search_records(result, state["search_query"])

        f = {}
        type_val = type_pills.get_value().lower()
        if type_val != "all":
            f["type"] = type_val
        if category_chips.selected:
            f["category"] = category_chips.selected
        bval = building_dropdown.selected
        if bval and bval != "All Buildings":
            # Convert short name back to id
            for b in NTU_BUILDINGS:
                if b["short"] == bval:
                    f["building_id"] = b["id"]
                    break
        status_val = status_pills.get_value().lower()
        if status_val != "all":
            f["status"] = status_val

        result = filter_records(result, f)

        sort_map = {
            "Date (New)": "date_desc", "Date (Old)": "date_asc",
            "Category": "category", "Building": "building", "Status": "status",
        }
        sort_key = sort_map.get(sort_dropdown.selected, "date_desc")
        result = sort_records(result, sort_key)

        state["filtered"] = result
        results_list.set_items(result, card_renderer)
        state["filters"]["type"] = type_val

    def reset_form():
        for field in form_fields:
            field.clear()
        form_type_toggle.selected = 0
        form_category.selected = None
        form_building.selected = None
        state["form_errors"] = {}

    def validate_and_submit():
        errors = {}
        if not form_title.text.strip():
            errors["title"] = "Title is required"
        if not form_category.selected:
            errors["category"] = "Select a category"
        if not form_building.selected:
            errors["building"] = "Select a building"
        if not form_name.text.strip():
            errors["name"] = "Name is required"
        if not form_contact.text.strip():
            errors["contact"] = "Contact is required"

        state["form_errors"] = errors
        if errors:
            return False

        # Find building id from full name
        building_id = "HIVE"
        for b in NTU_BUILDINGS:
            if b["name"] == form_building.selected:
                building_id = b["id"]
                break

        data = {
            "type": form_type_toggle.get_value().lower(),
            "category": form_category.selected,
            "title": form_title.text.strip(),
            "description": form_desc.text.strip(),
            "building_id": building_id,
            "location_detail": form_location.text.strip(),
            "reporter_name": form_name.text.strip(),
            "contact": form_contact.text.strip(),
        }
        state["records"] = add_record(state["records"], data)
        state["dirty"] = True
        reset_form()
        tab_toggle.selected = 0
        state["active_tab"] = "browse"
        return True

    # === Helper: scale mouse coordinates from screen to render surface ===
    def scale_mouse_pos(pos):
        """Convert screen mouse position to render_surface coordinates."""
        sw, sh = screen.get_size()
        # Compute the scaled rendering area (letterboxed)
        scale = min(sw / SCREEN_WIDTH, sh / SCREEN_HEIGHT)
        rw = int(SCREEN_WIDTH * scale)
        rh = int(SCREEN_HEIGHT * scale)
        ox = (sw - rw) // 2
        oy = (sh - rh) // 2
        # Map screen coords to render coords
        rx = int((pos[0] - ox) / scale)
        ry = int((pos[1] - oy) / scale)
        return (max(0, min(SCREEN_WIDTH - 1, rx)), max(0, min(SCREEN_HEIGHT - 1, ry)))

    def patch_event_pos(event):
        """Return a copy of the event with pos scaled to render coordinates."""
        if hasattr(event, 'pos'):
            scaled = scale_mouse_pos(event.pos)
            # Create a simple wrapper that overrides pos
            class ScaledEvent:
                def __init__(self, orig, new_pos):
                    self.__dict__.update({k: getattr(orig, k) for k in dir(orig)
                                          if not k.startswith('_')})
                    self.pos = new_pos
                    self.type = orig.type
            return ScaledEvent(event, scaled)
        return event

    # Monkey-patch pygame.mouse.get_pos to return scaled coords
    _original_get_pos = pygame.mouse.get_pos
    def scaled_get_pos():
        return scale_mouse_pos(_original_get_pos())
    pygame.mouse.get_pos = scaled_get_pos

    # === Game Loop ===
    running = True
    while running:
        frame_count += 1
        events = pygame.event.get()
        for raw_event in events:
            if raw_event.type == pygame.QUIT:
                running = False
                break

            # F11 or Alt+Enter to toggle fullscreen
            if raw_event.type == pygame.KEYDOWN:
                if raw_event.key == pygame.K_F11 or (raw_event.key == pygame.K_RETURN and raw_event.mod & pygame.KMOD_ALT):
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.RESIZABLE)

            # Scale mouse positions for UI events
            event = patch_event_pos(raw_event)

            # Add Report button in top bar
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if add_report_btn_rect and add_report_btn_rect.collidepoint(event.pos):
                    if state["active_tab"] == "add":
                        tab_toggle.selected = 0
                        state["active_tab"] = "browse"
                    else:
                        tab_toggle.selected = 1
                        state["active_tab"] = "add"

            if state["active_tab"] == "browse":
                old_query = search_input.text
                search_input.handle_event(event)
                if search_input.text != old_query:
                    state["search_query"] = search_input.text
                    recompute_filtered()

                if type_pills.handle_event(event):
                    recompute_filtered()
                if category_chips.handle_event(event):
                    recompute_filtered()
                if not building_dropdown.open and not sort_dropdown.open:
                    if status_pills.handle_event(event):
                        recompute_filtered()

                if building_dropdown.handle_event(event):
                    recompute_filtered()
                if sort_dropdown.handle_event(event):
                    recompute_filtered()

                if results_list.handle_event(event):
                    sel = results_list.get_selected()
                    state["selected"] = sel

                # Map area click (exclude panel areas)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and map_area_rect:
                    if map_area_rect.collidepoint(event.pos):
                        left_panel = pygame.Rect(0, TOP_BAR_H, LEFT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H)
                        right_panel = pygame.Rect(SCREEN_WIDTH - RIGHT_PANEL_W, TOP_BAR_H, RIGHT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H)
                        if not left_panel.collidepoint(event.pos) and not right_panel.collidepoint(event.pos):
                            filter_t = state["filters"].get("type", "all")
                            generate_and_open(state["records"], filter_t)

                # Right panel buttons
                if state["selected"]:
                    if claim_btn.handle_event(event):
                        rid = state["selected"]["id"]
                        update_record(state["records"], rid, "status", "claimed")
                        state["dirty"] = True
                    if resolve_btn.handle_event(event):
                        rid = state["selected"]["id"]
                        update_record(state["records"], rid, "status", "resolved")
                        state["dirty"] = True

                    for mbtn, match_record in match_view_btns:
                        if mbtn.handle_event(event):
                            state["selected"] = match_record
                            for i, item in enumerate(state["filtered"]):
                                if item["id"] == match_record["id"]:
                                    results_list.selected_index = i
                                    break

            else:
                form_type_toggle.handle_event(event)
                for field in form_fields:
                    field.handle_event(event)
                for dd in form_dropdowns:
                    dd.handle_event(event)
                if form_submit.handle_event(event):
                    validate_and_submit()

        # CT: Decomposition — dirty check handles all state updates in one place
        if state["dirty"]:
            state["records"] = auto_match_all(state["records"])
            save_records(state["records"])
            generate_only(state["records"])
            state["stats"] = get_stats(state["records"])
            if state["selected"]:
                state["selected"] = get_by_id(state["records"], state["selected"]["id"])
            recompute_filtered()
            state["dirty"] = False

        # Check hover over map area — exclude panel areas
        if map_area_rect:
            mpos = pygame.mouse.get_pos()
            left_panel = pygame.Rect(0, TOP_BAR_H, LEFT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H)
            right_panel = pygame.Rect(SCREEN_WIDTH - RIGHT_PANEL_W, TOP_BAR_H, RIGHT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H)
            hover_map = (map_area_rect.collidepoint(mpos)
                         and not left_panel.collidepoint(mpos)
                         and not right_panel.collidepoint(mpos))
        else:
            hover_map = False

        # === Drawing — all to render_surface at fixed 1280x720 ===
        rs = render_surface
        rs.fill(BG)

        # 1. Full-screen map (background layer)
        map_area_rect = draw_center_panel(rs, fonts, state["records"],
                                          state["filters"].get("type", "all"),
                                          hover_map=hover_map, frame_count=frame_count)

        # 2. Top bar (solid, on top of map)
        add_report_btn_rect = draw_top_bar(rs, fonts, state["stats"], state["active_tab"])

        # 3. Right panel semi-transparent overlay + components
        right_overlay = pygame.Surface((RIGHT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H), pygame.SRCALPHA)
        right_overlay.fill(OVERLAY_BG)
        rs.blit(right_overlay, (SCREEN_WIDTH - RIGHT_PANEL_W, TOP_BAR_H))
        pygame.draw.line(rs, BLUE, (SCREEN_WIDTH - RIGHT_PANEL_W, TOP_BAR_H),
                         (SCREEN_WIDTH - RIGHT_PANEL_W, SCREEN_HEIGHT), 1)

        if state["active_tab"] == "browse":
            search_input.draw(rs)

            # Section: SORT & LOCATION
            lbl = fonts["small"].render("SORT & LOCATION", True, TEXT_DIM)
            rs.blit(lbl, (lx, sort_section_y))
            sort_dropdown.draw(rs)
            building_dropdown.draw(rs)

            # Section: TYPE
            lbl = fonts["small"].render("TYPE", True, TEXT_DIM)
            rs.blit(lbl, (lx, type_section_y))
            type_pills.draw(rs)

            # Section: STATUS
            lbl = fonts["small"].render("STATUS", True, TEXT_DIM)
            rs.blit(lbl, (lx, status_section_y))
            status_pills.draw(rs)

            # Section: CATEGORY
            lbl = fonts["small"].render("CATEGORY", True, TEXT_DIM)
            rs.blit(lbl, (lx, category_section_y))
            category_chips.draw(rs)

            # Results divider + count
            pygame.draw.line(rs, BORDER, (lx - 12, results_count_y),
                             (lx - 12 + RIGHT_PANEL_W, results_count_y))
            count_txt = fonts["small"].render(f"> {len(state['filtered'])} results", True, TEXT_DIM)
            rs.blit(count_txt, (lx, results_count_y + 4))

            results_list.draw(rs)

            # Dropdown overlays last (on top)
            if sort_dropdown.open:
                sort_dropdown.draw_overlay(rs)
            if building_dropdown.open:
                building_dropdown.draw_overlay(rs)

        else:
            form_type_toggle.draw(rs)

            labels = [
                (form_category_label_y, "// CATEGORY"),
                (form_title_label_y, "// TITLE"),
                (form_desc_label_y, "// DESCRIPTION"),
                (form_building_label_y, "// BUILDING"),
                (form_location_label_y, "// LOCATION DETAIL"),
                (form_name_label_y, "// YOUR NAME"),
                (form_contact_label_y, "// CONTACT"),
            ]
            for ly, text in labels:
                lbl = fonts["small"].render(text, True, BLUE)
                rs.blit(lbl, (lx, ly))

            form_category.draw(rs)
            form_title.draw(rs)
            form_desc.draw(rs)
            form_building.draw(rs)
            form_location.draw(rs)
            form_name.draw(rs)
            form_contact.draw(rs)
            form_submit.draw(rs)

            error_font = fonts["small"]
            err_positions = {
                "category": form_category.rect.bottom + 2,
                "title": form_title.rect.bottom + 2,
                "building": form_building.rect.bottom + 2,
                "name": form_name.rect.bottom + 2,
                "contact": form_contact.rect.bottom + 2,
            }
            for key, ey in err_positions.items():
                if key in state["form_errors"]:
                    err_txt = error_font.render(state["form_errors"][key], True, LOST_RED)
                    rs.blit(err_txt, (lx, ey))

            form_category.draw_overlay(rs)
            form_building.draw_overlay(rs)

        # Left panel (detail / stats)
        if state["selected"]:
            detail_y = draw_detail_panel(rs, fonts, state["selected"])

            if detail_y:
                claim_btn.rect.y = detail_y
                resolve_btn.rect.y = detail_y
                claim_btn.draw(rs)
                resolve_btn.draw(rs)

                my = detail_y + 40
                match_header = fonts["bold"].render("// POSSIBLE MATCHES", True, BLUE)
                rs.blit(match_header, (rp_x, my))
                my += 22

                matches = find_matches(state["records"], state["selected"], threshold=0.35)
                match_view_btns = []
                score_bar = ScoreBar(fonts["small"])
                badge = Badge(fonts["small"])

                for match_record, score in matches[:3]:
                    if my + 65 > SCREEN_HEIGHT:
                        break
                    card_rect = pygame.Rect(rp_x, my, LEFT_PANEL_W - 24, 60)
                    pygame.draw.rect(rs, CARD_BG, card_rect)
                    pygame.draw.rect(rs, BORDER, card_rect, 1)

                    type_bg = LOST_RED if match_record["type"] == "lost" else FOUND_GREEN
                    badge.draw(rs, rp_x + 8, my + 6, match_record["type"].upper(), type_bg)

                    title_txt = fonts["small"].render(match_record["title"][:25], True, TEXT_DARK)
                    rs.blit(title_txt, (rp_x + 8, my + 24))

                    building = next((b for b in NTU_BUILDINGS if b["id"] == match_record["building_id"]), None)
                    bname = building["short"] if building else match_record["building_id"]
                    b_txt = fonts["small"].render(bname, True, TEXT_DIM)
                    rs.blit(b_txt, (rp_x + 8, my + 40))

                    score_bar.draw(rs, rp_x + 80, my + 42, 100, score)

                    view_btn = Button(rp_x + LEFT_PANEL_W - 64, my + 6, 48, 20, "View", "secondary", fonts["small"])
                    view_btn.draw(rs)
                    match_view_btns.append((view_btn, match_record))

                    my += 66
        else:
            draw_stats_dashboard(rs, fonts, state["stats"])
            match_view_btns = []

        # === Scale render_surface to screen (letterboxed) ===
        sw, sh = screen.get_size()
        scale = min(sw / SCREEN_WIDTH, sh / SCREEN_HEIGHT)
        rw = int(SCREEN_WIDTH * scale)
        rh = int(SCREEN_HEIGHT * scale)
        ox = (sw - rw) // 2
        oy = (sh - rh) // 2

        screen.fill(BLACK)  # letterbox bars
        scaled = pygame.transform.smoothscale(render_surface, (rw, rh))
        screen.blit(scaled, (ox, oy))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
