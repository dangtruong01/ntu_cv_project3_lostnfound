"""
ui.py — All Pygame UI components (panels, buttons, forms, cards)
Member 3's module (UI component) — Dark mode terminal aesthetic
"""

import pygame
import math
import os
from datetime import datetime
from constants import *


# === Font helper ===

def _get_mono_font(size, bold=False):
    """Load a monospace font with fallback chain."""
    for name in ["consolas", "couriernew", "dejavusansmono", "monospace"]:
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f:
                return f
        except Exception:
            continue
    return pygame.font.SysFont(None, size, bold=bold)


# === Text utilities ===

def _wrap_text(text, font, max_w):
    """Word-wrap text to fit within max_w pixels. Returns list of lines."""
    if not text:
        return [""]
    words = text.replace("\n", " \n ").split(" ")
    lines = []
    current = ""
    for word in words:
        if word == "\n":
            lines.append(current)
            current = ""
            continue
        test = current + (" " if current else "") + word
        if font.size(test)[0] <= max_w:
            current = test
        else:
            if current:
                lines.append(current)
            if font.size(word)[0] > max_w:
                while word:
                    for i in range(len(word), 0, -1):
                        if font.size(word[:i])[0] <= max_w:
                            lines.append(word[:i])
                            word = word[i:]
                            break
                    else:
                        lines.append(word[0])
                        word = word[1:]
                current = ""
            else:
                current = word
    lines.append(current)
    return lines


def _truncate_text(text, font, max_w):
    """Truncate text with ellipsis to fit within max_w pixels."""
    if font.size(text)[0] <= max_w:
        return text
    for i in range(len(text), 0, -1):
        truncated = text[:i] + ".."
        if font.size(truncated)[0] <= max_w:
            return truncated
    return ".."


def _time_ago(date_str):
    """Convert a date string to a human-readable relative time like '2d' or '1w'."""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        delta = (datetime.now() - d).days
        if delta == 0:
            return "today"
        elif delta == 1:
            return "1d"
        elif delta < 7:
            return f"{delta}d"
        elif delta < 30:
            return f"{delta // 7}w"
        elif delta < 365:
            return f"{delta // 30}mo"
        else:
            return f"{delta // 365}y"
    except (ValueError, TypeError):
        return ""


def _gps_to_pixel(lat, lon, map_rect, img_w, img_h):
    """Convert GPS coordinates to pixel position within the map image area."""
    lat_min, lat_max = 1.3390, 1.3570
    lon_min, lon_max = 103.6760, 103.6920

    nx = (lon - lon_min) / (lon_max - lon_min)
    ny = 1.0 - (lat - lat_min) / (lat_max - lat_min)

    px = map_rect.x + int(nx * map_rect.w)
    py = map_rect.y + int(ny * map_rect.h)
    return px, py


# Cached map image — loaded once
_map_image_cache = None


def _load_map_image():
    """Load assets/map.png, apply dark tint, and cache it."""
    global _map_image_cache
    if _map_image_cache is not None:
        return _map_image_cache
    map_path = os.path.join(os.path.dirname(__file__), "assets", "map.png")
    if os.path.exists(map_path):
        img = pygame.image.load(map_path).convert()
        # Apply dark tint overlay to match dark theme
        tint = pygame.Surface(img.get_size(), pygame.SRCALPHA)
        tint.fill((13, 17, 23, 140))  # dark overlay at ~55% opacity
        img.blit(tint, (0, 0))
        _map_image_cache = img
    return _map_image_cache


# === Reusable UI Components ===

class TextInput:
    # CT: Abstraction — encapsulates text input behavior
    def __init__(self, x, y, w, h, placeholder="", font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.placeholder = placeholder
        self.font = font or _get_mono_font(12)
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0
        self._scroll_offset = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                self.active = False
            elif event.unicode and event.unicode.isprintable():
                self.text += event.unicode
            return True
        return False

    def draw(self, surface):
        bg = PANEL_BG if self.active else SIDEBAR_BG
        border_color = BLUE if self.active else BORDER
        border_w = 2 if self.active else 1

        pygame.draw.rect(surface, bg, self.rect, border_radius=3)
        pygame.draw.rect(surface, border_color, self.rect, border_w, border_radius=3)

        pad = 10
        max_w = self.rect.w - pad * 2

        display_text = self.text
        if not display_text and not self.active:
            txt_surface = self.font.render(self.placeholder, True, TEXT_DIM)
            surface.blit(txt_surface, (self.rect.x + pad, self.rect.y + (self.rect.h - txt_surface.get_height()) // 2))
        else:
            text_w = self.font.size(display_text)[0]
            if text_w > max_w:
                self._scroll_offset = text_w - max_w
            else:
                self._scroll_offset = 0

            clip_prev = surface.get_clip()
            surface.set_clip(pygame.Rect(self.rect.x + pad, self.rect.y, max_w, self.rect.h))
            txt_surface = self.font.render(display_text, True, TEXT_DARK)
            surface.blit(txt_surface, (self.rect.x + pad - self._scroll_offset,
                                       self.rect.y + (self.rect.h - txt_surface.get_height()) // 2))
            surface.set_clip(clip_prev)

            if self.active:
                self.cursor_timer += 1
                if self.cursor_timer % 60 < 30:
                    cx = self.rect.x + pad + text_w - self._scroll_offset
                    cx = min(cx, self.rect.right - pad)
                    pygame.draw.line(surface, BLUE, (cx, self.rect.y + 4), (cx, self.rect.y + self.rect.h - 4))

    def clear(self):
        self.text = ""
        self._scroll_offset = 0


class MultilineInput:
    # CT: Abstraction — multiline text input with auto word-wrap
    def __init__(self, x, y, w, h, placeholder="", font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.placeholder = placeholder
        self.font = font or _get_mono_font(12)
        self.active = False
        self._line_h = 18

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                self.text += "\n"
            elif event.unicode and event.unicode.isprintable():
                self.text += event.unicode
            return True
        return False

    def draw(self, surface):
        bg = PANEL_BG if self.active else SIDEBAR_BG
        border_color = BLUE if self.active else BORDER
        border_w = 2 if self.active else 1

        pygame.draw.rect(surface, bg, self.rect, border_radius=3)
        pygame.draw.rect(surface, border_color, self.rect, border_w, border_radius=3)

        pad = 10
        max_w = self.rect.w - pad * 2
        max_lines = max(1, (self.rect.h - 8) // self._line_h)

        if not self.text and not self.active:
            txt_surface = self.font.render(self.placeholder, True, TEXT_DIM)
            surface.blit(txt_surface, (self.rect.x + pad, self.rect.y + 6))
        else:
            wrapped = _wrap_text(self.text, self.font, max_w)
            visible = wrapped[-max_lines:]

            clip_prev = surface.get_clip()
            surface.set_clip(self.rect)
            for i, line in enumerate(visible):
                txt_surface = self.font.render(line, True, TEXT_DARK)
                surface.blit(txt_surface, (self.rect.x + pad, self.rect.y + 6 + i * self._line_h))
                # Subtle horizontal rule between lines
                if i < len(visible) - 1:
                    ly = self.rect.y + 6 + (i + 1) * self._line_h - 2
                    pygame.draw.line(surface, BORDER, (self.rect.x + pad, ly), (self.rect.x + pad + max_w, ly))
            surface.set_clip(clip_prev)

    def clear(self):
        self.text = ""


class Button:
    # CT: Abstraction — reusable button with multiple styles, square corners
    def __init__(self, x, y, w, h, text, style="primary", font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.style = style
        self.font = font or _get_mono_font(12, bold=True)
        self.hovered = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, surface):
        if self.style == "primary":
            bg = BLUE_DARK if self.hovered else BLUE
            fg = TEXT_DARK
            pygame.draw.rect(surface, bg, self.rect)
            if self.hovered:
                pygame.draw.line(surface, BLUE, (self.rect.x, self.rect.y),
                                 (self.rect.right, self.rect.y), 1)
        elif self.style == "danger":
            bg = (200, 60, 70) if self.hovered else LOST_RED
            fg = WHITE
            pygame.draw.rect(surface, bg, self.rect)
        else:  # secondary
            bg = SIDEBAR_BG
            fg = TEXT_DARK if self.hovered else TEXT_MID
            border = BORDER_LIGHT if self.hovered else BORDER
            pygame.draw.rect(surface, bg, self.rect)
            pygame.draw.rect(surface, border, self.rect, 1)

        txt = self.font.render(self.text, True, fg)
        tx = self.rect.x + (self.rect.w - txt.get_width()) // 2
        ty = self.rect.y + (self.rect.h - txt.get_height()) // 2
        surface.blit(txt, (tx, ty))


class PillToggle:
    # CT: Abstraction — exclusive selection toggle, flat rectangular tabs
    def __init__(self, x, y, options, selected=0, font=None, pill_w=70, pill_h=28):
        self.x = x
        self.y = y
        self.options = options
        self.selected = selected
        self.font = font or _get_mono_font(12, bold=True)
        self.pill_w = pill_w
        self.pill_h = pill_h
        self.rects = []
        self._build_rects()

    def _build_rects(self):
        self.rects = []
        cx = self.x
        for opt in self.options:
            self.rects.append(pygame.Rect(cx, self.y, self.pill_w, self.pill_h))
            cx += self.pill_w + 4

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(event.pos):
                    self.selected = i
                    return True
        return False

    def get_value(self):
        return self.options[self.selected]

    def draw(self, surface):
        for i, (rect, opt) in enumerate(zip(self.rects, self.options)):
            if i == self.selected:
                pygame.draw.rect(surface, BLUE_LIGHT, rect)
                color = BLUE
                # Blue bottom border (2px underline)
                pygame.draw.line(surface, BLUE, (rect.x, rect.bottom - 2),
                                 (rect.right, rect.bottom - 2), 2)
            else:
                pygame.draw.rect(surface, BG, rect)
                color = TEXT_DIM
                pygame.draw.line(surface, BORDER, (rect.x, rect.bottom - 1),
                                 (rect.right, rect.bottom - 1), 1)
            txt = self.font.render(opt, True, color)
            surface.blit(txt, (rect.x + (rect.w - txt.get_width()) // 2,
                               rect.y + (rect.h - txt.get_height()) // 2))


class Dropdown:
    # CT: Abstraction — dropdown selector with overlay
    def __init__(self, x, y, w, h, options, placeholder="Select...", font=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.options = options
        self.placeholder = placeholder
        self.font = font or _get_mono_font(12)
        self.selected = None
        self.open = False
        self.scroll_offset = 0
        self.max_visible = 8

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.open:
                for i in range(min(self.max_visible, len(self.options) - self.scroll_offset)):
                    idx = self.scroll_offset + i
                    opt_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.h + i * self.rect.h,
                                           self.rect.w, self.rect.h)
                    if opt_rect.collidepoint(event.pos):
                        self.selected = self.options[idx]
                        self.open = False
                        self.scroll_offset = 0
                        return True
                self.open = False
                self.scroll_offset = 0
            elif self.rect.collidepoint(event.pos):
                self.open = True
                self.scroll_offset = 0
        if event.type == pygame.MOUSEWHEEL and self.open:
            max_offset = max(0, len(self.options) - self.max_visible)
            self.scroll_offset = max(0, min(max_offset, self.scroll_offset - event.y))
            return True
        return False

    def draw(self, surface):
        pygame.draw.rect(surface, SIDEBAR_BG, self.rect, border_radius=3)
        border_color = BLUE if self.open else BORDER
        pygame.draw.rect(surface, border_color, self.rect, 1, border_radius=3)

        display = self.selected if self.selected else self.placeholder
        display_str = str(display)
        max_chars = (self.rect.w - 30) // 7
        if len(display_str) > max_chars:
            display_str = display_str[:max_chars - 2] + ".."
        txt = self.font.render(display_str, True, TEXT_DARK if self.selected else TEXT_DIM)
        surface.blit(txt, (self.rect.x + 8, self.rect.y + (self.rect.h - txt.get_height()) // 2))

        # Chevron
        chevron = "\u25be" if not self.open else "\u25b4"
        ch_txt = self.font.render(chevron, True, TEXT_DIM)
        surface.blit(ch_txt, (self.rect.right - 18, self.rect.y + (self.rect.h - ch_txt.get_height()) // 2))

    def draw_overlay(self, surface):
        """Draw the dropdown overlay on top of everything."""
        if not self.open:
            return
        visible = min(self.max_visible, len(self.options) - self.scroll_offset)
        hover_pos = pygame.mouse.get_pos()
        for i in range(visible):
            idx = self.scroll_offset + i
            opt = self.options[idx]
            opt_rect = pygame.Rect(self.rect.x, self.rect.y + self.rect.h + i * self.rect.h,
                                   self.rect.w, self.rect.h)
            is_hover = opt_rect.collidepoint(hover_pos)
            bg = BLUE_LIGHT if is_hover else PANEL_BG
            pygame.draw.rect(surface, bg, opt_rect)
            pygame.draw.rect(surface, BORDER, opt_rect, 1)

            # Selected item left accent bar
            if opt == self.selected:
                pygame.draw.rect(surface, BLUE, (opt_rect.x, opt_rect.y, 2, opt_rect.h))

            opt_str = str(opt)
            max_chars = (self.rect.w - 16) // 7
            if len(opt_str) > max_chars:
                opt_str = opt_str[:max_chars - 2] + ".."
            opt_txt = self.font.render(opt_str, True, TEXT_DARK)
            surface.blit(opt_txt, (opt_rect.x + 8, opt_rect.y + (opt_rect.h - opt_txt.get_height()) // 2))

        if len(self.options) > self.max_visible:
            indicator_y = self.rect.y + self.rect.h + visible * self.rect.h - 2
            ind_txt = self.font.render(f"  ({len(self.options)} items)", True, TEXT_DIM)
            surface.blit(ind_txt, (self.rect.x + 4, indicator_y))


class ChipGroup:
    # CT: Abstraction — single-select horizontal chips, square corners
    def __init__(self, x, y, options, font=None, chip_h=26, max_w=280):
        self.base_x = x
        self.base_y = y
        self.options = options
        self.selected = None
        self.font = font or _get_mono_font(11)
        self.chip_h = chip_h
        self.max_w = max_w
        self.rects = []
        self.total_h = chip_h
        self._build_rects()

    def _build_rects(self):
        self.rects = []
        cx = self.base_x
        cy = self.base_y
        for opt in self.options:
            w = self.font.size(opt)[0] + 16
            if cx + w > self.base_x + self.max_w and cx != self.base_x:
                cx = self.base_x
                cy += self.chip_h + 4
            self.rects.append(pygame.Rect(cx, cy, w, self.chip_h))
            cx += w + 4
        self.total_h = (cy - self.base_y) + self.chip_h

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(event.pos):
                    if self.selected == self.options[i]:
                        self.selected = None
                    else:
                        self.selected = self.options[i]
                    return True
        return False

    def draw(self, surface):
        for i, (rect, opt) in enumerate(zip(self.rects, self.options)):
            if opt == self.selected:
                pygame.draw.rect(surface, BLUE_LIGHT, rect)
                pygame.draw.rect(surface, BLUE, rect, 1)
                color = BLUE
            else:
                pygame.draw.rect(surface, SIDEBAR_BG, rect)
                pygame.draw.rect(surface, BORDER, rect, 1)
                color = TEXT_DIM
            txt = self.font.render(opt, True, color)
            surface.blit(txt, (rect.x + 8, rect.y + (rect.h - txt.get_height()) // 2))


class Badge:
    # CT: Abstraction — colored square label
    def __init__(self, font=None):
        self.font = font or _get_mono_font(11, bold=True)

    def draw(self, surface, x, y, text, bg_color, fg_color=WHITE):
        w = self.font.size(text)[0] + 12
        h = 20
        rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, bg_color, rect)  # square corners
        txt = self.font.render(text, True, fg_color)
        surface.blit(txt, (x + 6, y + (h - txt.get_height()) // 2))
        return w


class ScoreBar:
    # CT: Abstraction — gradient fill bar with label
    def __init__(self, font=None):
        self.font = font or _get_mono_font(11)

    def draw(self, surface, x, y, w, score, h=14):
        bg_rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, SIDEBAR_BG, bg_rect)
        fill_w = int(w * score)
        if fill_w > 0:
            # Gradient: LOST_RED at 0% -> MATCHED_GOLD at 50% -> FOUND_GREEN at 100%
            if score <= 0.5:
                t = score / 0.5
                r = int(LOST_RED[0] + (MATCHED_GOLD[0] - LOST_RED[0]) * t)
                g = int(LOST_RED[1] + (MATCHED_GOLD[1] - LOST_RED[1]) * t)
                b = int(LOST_RED[2] + (MATCHED_GOLD[2] - LOST_RED[2]) * t)
            else:
                t = (score - 0.5) / 0.5
                r = int(MATCHED_GOLD[0] + (FOUND_GREEN[0] - MATCHED_GOLD[0]) * t)
                g = int(MATCHED_GOLD[1] + (FOUND_GREEN[1] - MATCHED_GOLD[1]) * t)
                b = int(MATCHED_GOLD[2] + (FOUND_GREEN[2] - MATCHED_GOLD[2]) * t)
            color = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
            fill_rect = pygame.Rect(x, y, fill_w, h)
            pygame.draw.rect(surface, color, fill_rect)
        label = f"{score:.0%}"
        txt = self.font.render(label, True, TEXT_MID)
        surface.blit(txt, (x + w + 6, y + (h - txt.get_height()) // 2))


class ScrollList:
    # CT: Abstraction — scrollable list with render callback
    def __init__(self, x, y, w, h, item_height=80):
        self.rect = pygame.Rect(x, y, w, h)
        self.item_height = item_height
        self.scroll_y = 0
        self.items = []
        self.render_fn = None
        self.selected_index = -1

    def set_items(self, items, render_fn):
        self.items = items
        self.render_fn = render_fn
        self.scroll_y = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL and self.rect.collidepoint(pygame.mouse.get_pos()):
            self.scroll_y -= event.y * 30
            max_scroll = max(0, len(self.items) * self.item_height - self.rect.h)
            self.scroll_y = max(0, min(self.scroll_y, max_scroll))
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            rel_y = event.pos[1] - self.rect.y + self.scroll_y
            index = int(rel_y // self.item_height)
            if 0 <= index < len(self.items):
                self.selected_index = index
                return True
        return False

    def get_selected(self):
        if 0 <= self.selected_index < len(self.items):
            return self.items[self.selected_index]
        return None

    def draw(self, surface):
        clip = surface.get_clip()
        surface.set_clip(self.rect)

        for i, item in enumerate(self.items):
            iy = self.rect.y + i * self.item_height - self.scroll_y
            if iy + self.item_height < self.rect.y or iy > self.rect.bottom:
                continue
            item_rect = pygame.Rect(self.rect.x, iy, self.rect.w, self.item_height)
            if self.render_fn:
                self.render_fn(surface, item_rect, item, i == self.selected_index)

        surface.set_clip(clip)

        # Scrollbar — thin (3px), BORDER track, BLUE thumb
        if self.items:
            total_h = len(self.items) * self.item_height
            if total_h > self.rect.h:
                # Track
                track_rect = pygame.Rect(self.rect.right - 3, self.rect.y, 3, self.rect.h)
                pygame.draw.rect(surface, BORDER, track_rect)
                # Thumb
                bar_h = max(20, int(self.rect.h * self.rect.h / total_h))
                bar_y = self.rect.y + int(self.scroll_y / total_h * self.rect.h)
                bar_rect = pygame.Rect(self.rect.right - 3, bar_y, 3, bar_h)
                pygame.draw.rect(surface, BLUE, bar_rect)


# === Panel Drawing Functions ===

def draw_top_bar(surface, fonts, stats=None, active_tab="browse"):
    """Draw the top navigation bar with logo, stats, and Add Report / Browse toggle button."""
    pygame.draw.rect(surface, PANEL_BG, (0, 0, SCREEN_WIDTH, TOP_BAR_H))
    pygame.draw.line(surface, BLUE, (0, TOP_BAR_H - 1), (SCREEN_WIDTH, TOP_BAR_H - 1))

    # Title
    title_txt = fonts["title"].render("NTU LOST & FOUND", True, TEXT_DARK)
    surface.blit(title_txt, (16, (TOP_BAR_H - title_txt.get_height()) // 2))

    # Toggle button — text changes based on active tab
    btn_w, btn_h = 148, 32
    btn_x = SCREEN_WIDTH - btn_w - 12
    btn_y = (TOP_BAR_H - btn_h) // 2
    add_btn_rect = pygame.Rect(btn_x, btn_y, btn_w, btn_h)

    hover = add_btn_rect.collidepoint(pygame.mouse.get_pos())
    if active_tab == "add":
        # Show "Browse" button to go back
        btn_bg = SIDEBAR_BG if not hover else BORDER
        pygame.draw.rect(surface, btn_bg, add_btn_rect)
        pygame.draw.rect(surface, BLUE, add_btn_rect, 1)
        btn_txt = fonts["bold"].render("[ < BROWSE ]", True, BLUE)
    else:
        # Show "Add Report" button
        btn_bg = BLUE_DARK if hover else BLUE
        pygame.draw.rect(surface, btn_bg, add_btn_rect)
        btn_txt = fonts["bold"].render("[ + ADD REPORT ]", True, BLACK)
    surface.blit(btn_txt, (btn_x + (btn_w - btn_txt.get_width()) // 2,
                            btn_y + (btn_h - btn_txt.get_height()) // 2))

    # Live stats counters — left of button
    if stats:
        stat_items = [
            (f"\u25cf {stats.get('lost_open', 0)} lost", LOST_RED),
            (f"\u25cf {stats.get('found_open', 0)} found", FOUND_GREEN),
            (f"\u25cf {stats.get('matched', 0)} matched", MATCHED_GOLD),
        ]
        rx = btn_x - 16
        cy = TOP_BAR_H // 2
        for text, color in reversed(stat_items):
            txt = fonts["small"].render(text, True, color)
            rx -= txt.get_width()
            surface.blit(txt, (rx, cy - txt.get_height() // 2))
            rx -= 16

    return add_btn_rect


def render_report_card(surface, rect, record, selected, fonts=None):
    """Render a single report card — dark theme with left color border."""
    if fonts is None:
        fonts = {
            "normal": _get_mono_font(12),
            "small": _get_mono_font(10),
            "bold": _get_mono_font(12, bold=True),
        }

    # Background
    bg = BLUE_LIGHT if selected else CARD_BG
    pygame.draw.rect(surface, bg, rect)
    # Bottom border
    pygame.draw.line(surface, BORDER, (rect.x, rect.bottom - 1), (rect.right, rect.bottom - 1))

    # Left color border (3px)
    if record["status"] == "matched":
        left_color = MATCHED_GOLD
    elif record["type"] == "lost":
        left_color = LOST_RED
    else:
        left_color = FOUND_GREEN
    pygame.draw.rect(surface, left_color, (rect.x, rect.y, 3, rect.h))

    x, y = rect.x + 12, rect.y + 8
    card_max_w = rect.w - 24

    badge = Badge(fonts["small"])
    type_bg = LOST_RED if record["type"] == "lost" else FOUND_GREEN
    bw = badge.draw(surface, x, y, record["type"].upper(), type_bg)
    badge.draw(surface, x + bw + 4, y, record["category"], SIDEBAR_BG, TEXT_MID)

    title_display = _truncate_text(record["title"], fonts["bold"], card_max_w)
    title_txt = fonts["bold"].render(title_display, True, TEXT_DARK)
    surface.blit(title_txt, (x, y + 24))

    # Building + time ago
    building = next((b for b in NTU_BUILDINGS if b["id"] == record["building_id"]), None)
    loc_name = building["short"] if building else record["building_id"]
    ago = _time_ago(record["date_reported"])
    info = f"{loc_name}  \u00b7  {ago}"
    info_display = _truncate_text(info, fonts["small"], card_max_w)
    info_txt = fonts["small"].render(info_display, True, TEXT_DIM)
    surface.blit(info_txt, (x, y + 46))


def draw_center_panel(surface, fonts, records, filter_type="all", hover_map=False, frame_count=0):
    """Draw full-screen map background with live report dots."""
    map_area = pygame.Rect(0, TOP_BAR_H, SCREEN_WIDTH, SCREEN_HEIGHT - TOP_BAR_H)

    map_img = _load_map_image()
    if map_img:
        img_w, img_h = map_img.get_size()
        # Cover the entire area (crop overflow rather than letterbox)
        scale = max(map_area.w / img_w, map_area.h / img_h)
        new_w = int(img_w * scale)
        new_h = int(img_h * scale)
        scaled = pygame.transform.smoothscale(map_img, (new_w, new_h))

        mx = map_area.x + (map_area.w - new_w) // 2
        my = map_area.y + (map_area.h - new_h) // 2
        surface.blit(scaled, (mx, my))

        map_draw_rect = map_area

        # Overlay live report dots at GPS positions
        building_reports = {}
        for r in records:
            bid = r["building_id"]
            if bid not in building_reports:
                building_reports[bid] = {"lost": 0, "found": 0, "matched": 0, "other": 0}
            if r["status"] in ("matched",):
                building_reports[bid]["matched"] += 1
            elif r["status"] in ("claimed", "resolved"):
                building_reports[bid]["other"] += 1
            elif r["type"] == "lost":
                building_reports[bid]["lost"] += 1
            else:
                building_reports[bid]["found"] += 1

        for b in NTU_BUILDINGS:
            if b["id"] not in building_reports:
                continue
            counts = building_reports[b["id"]]
            px, py = _gps_to_pixel(b["lat"], b["lon"], map_draw_rect, new_w, new_h)

            if not map_draw_rect.collidepoint(px, py):
                continue

            dot_r = 7
            total = counts["lost"] + counts["found"] + counts["matched"] + counts["other"]
            if total == 0:
                continue

            if counts["lost"] >= counts["found"]:
                dot_color = LOST_RED
            else:
                dot_color = FOUND_GREEN
            if counts["matched"] > counts["lost"] and counts["matched"] > counts["found"]:
                dot_color = MATCHED_GOLD

            pulse = 1.0 + 0.15 * math.sin(frame_count * 0.06 + hash(b["id"]) % 10)
            r_draw = int(dot_r * pulse)

            glow_surf = pygame.Surface((r_draw * 4, r_draw * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*dot_color, 50), (r_draw * 2, r_draw * 2), r_draw * 2)
            surface.blit(glow_surf, (px - r_draw * 2, py - r_draw * 2))

            pygame.draw.circle(surface, dot_color, (px, py), r_draw)
            pygame.draw.circle(surface, WHITE, (px, py), r_draw, 1)

            if total > 1:
                count_font = _get_mono_font(9, bold=True)
                count_txt = count_font.render(str(total), True, WHITE)
                badge_w = max(14, count_txt.get_width() + 6)
                badge_rect = pygame.Rect(px + dot_r - 2, py - dot_r - 4, badge_w, 14)
                pygame.draw.rect(surface, dot_color, badge_rect)
                surface.blit(count_txt, (badge_rect.x + (badge_w - count_txt.get_width()) // 2,
                                         badge_rect.y + 1))

    else:
        pygame.draw.rect(surface, (18, 24, 32), map_area)
        fallback = fonts["heading"].render("> map.png not found — run generate_map_png.py", True, TEXT_DIM)
        surface.blit(fallback, (map_area.x + 40, map_area.centery))

    # Hover overlay animation (only on exposed map area between panels)
    if hover_map:
        # Draw overlay only on the center gap between panels
        gap_x = LEFT_PANEL_W
        gap_w = SCREEN_WIDTH - LEFT_PANEL_W - RIGHT_PANEL_W
        overlay = pygame.Surface((gap_w, map_area.h), pygame.SRCALPHA)
        alpha = 30 + int(15 * math.sin(frame_count * 0.08))
        overlay.fill((88, 166, 255, alpha))
        surface.blit(overlay, (gap_x, map_area.y))

        click_font = _get_mono_font(13, bold=True)
        click_txt = click_font.render("Click map to open in browser", True, WHITE)
        shadow = click_font.render("Click map to open in browser", True, BLACK)
        ctx = gap_x + (gap_w - click_txt.get_width()) // 2
        cty = map_area.y + (map_area.h - click_txt.get_height()) // 2
        surface.blit(shadow, (ctx + 1, cty + 1))
        surface.blit(click_txt, (ctx, cty))

    return map_area


def draw_detail_panel(surface, fonts, record, matches=None):
    """Draw the left floating panel with record details — semi-transparent overlay."""
    panel_x = 0
    panel_rect = pygame.Rect(panel_x, TOP_BAR_H, LEFT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H)

    # Semi-transparent overlay background
    overlay = pygame.Surface((panel_rect.w, panel_rect.h), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    surface.blit(overlay, (panel_rect.x, panel_rect.y))
    # Blue border on inner edge (right side, facing map)
    pygame.draw.line(surface, BLUE, (LEFT_PANEL_W - 1, TOP_BAR_H),
                     (LEFT_PANEL_W - 1, SCREEN_HEIGHT), 1)

    if record is None:
        return

    x = panel_x + 12
    y = TOP_BAR_H + 16

    # Header background (slightly lighter semi-transparent)
    header_overlay = pygame.Surface((LEFT_PANEL_W, 80), pygame.SRCALPHA)
    header_overlay.fill((30, 35, 44, 230))
    surface.blit(header_overlay, (panel_x, TOP_BAR_H))
    pygame.draw.line(surface, BORDER, (panel_x, TOP_BAR_H + 80),
                     (panel_x + LEFT_PANEL_W, TOP_BAR_H + 80))

    # Type + category badges (square corners)
    badge = Badge(fonts["small"])
    type_bg = LOST_RED if record["type"] == "lost" else FOUND_GREEN
    bw = badge.draw(surface, x, y, record["type"].upper(), type_bg)
    badge.draw(surface, x + bw + 4, y, record["category"], SIDEBAR_BG, TEXT_MID)
    y += 28

    max_w = LEFT_PANEL_W - 24

    # Title
    title_lines = _wrap_text(record["title"], fonts["heading"], max_w)
    for line in title_lines[:2]:
        title = fonts["heading"].render(line, True, TEXT_DARK)
        surface.blit(title, (x, y))
        y += title.get_height() + 2
    y += 12

    # Section: LOCATION
    sec_label = fonts["small"].render("// LOCATION", True, BLUE)
    surface.blit(sec_label, (x, y))
    y += 16

    building = next((b for b in NTU_BUILDINGS if b["id"] == record["building_id"]), None)
    loc = building["name"] if building else record["building_id"]
    loc_display = _truncate_text(loc, fonts["normal"], max_w)
    loc_txt = fonts["normal"].render(loc_display, True, TEXT_MID)
    surface.blit(loc_txt, (x, y))
    y += 18
    detail_display = _truncate_text(record["location_detail"], fonts["small"], max_w)
    detail_txt = fonts["small"].render(detail_display, True, TEXT_DIM)
    surface.blit(detail_txt, (x, y))
    y += 22

    # Date + time
    dt_txt = fonts["small"].render(f"{record['date_reported']}  {record['time_reported']}", True, TEXT_DIM)
    surface.blit(dt_txt, (x, y))
    y += 22

    # Section: DESCRIPTION
    sec_label2 = fonts["small"].render("// DESCRIPTION", True, BLUE)
    surface.blit(sec_label2, (x, y))
    y += 16

    desc_lines = _wrap_text(record["description"], fonts["small"], max_w)
    for line in desc_lines[:5]:
        lt = fonts["small"].render(line, True, TEXT_MID)
        surface.blit(lt, (x, y))
        y += 16
    y += 8

    # Section: CONTACT
    sec_label3 = fonts["small"].render("// CONTACT", True, BLUE)
    surface.blit(sec_label3, (x, y))
    y += 16

    contact_display = _truncate_text(record["contact"], fonts["normal"], max_w)
    contact_txt = fonts["normal"].render(contact_display, True, BLUE)
    surface.blit(contact_txt, (x, y))
    y += 24

    # Status badge (square)
    status_colors = {"open": BLUE, "matched": MATCHED_GOLD, "claimed": CLAIMED_GRAY, "resolved": CLAIMED_GRAY}
    badge.draw(surface, x, y, record["status"].upper(), status_colors.get(record["status"], CLAIMED_GRAY))
    y += 30

    return y


def draw_stats_dashboard(surface, fonts, stats):
    """Draw the stats dashboard — semi-transparent floating overlay, 2x2 grid."""
    panel_x = 0
    panel_rect = pygame.Rect(panel_x, TOP_BAR_H, LEFT_PANEL_W, SCREEN_HEIGHT - TOP_BAR_H)

    # Semi-transparent overlay background
    overlay = pygame.Surface((panel_rect.w, panel_rect.h), pygame.SRCALPHA)
    overlay.fill(OVERLAY_BG)
    surface.blit(overlay, (panel_rect.x, panel_rect.y))
    # Blue border on inner edge
    pygame.draw.line(surface, BLUE, (LEFT_PANEL_W - 1, TOP_BAR_H),
                     (LEFT_PANEL_W - 1, SCREEN_HEIGHT), 1)

    x = panel_x + 12
    y = TOP_BAR_H + 20

    header = fonts["heading"].render("// DASHBOARD", True, BLUE)
    surface.blit(header, (x, y))
    y += 36

    card_data = [
        ("LOST OPEN", stats.get("lost_open", 0), LOST_RED),
        ("FOUND OPEN", stats.get("found_open", 0), FOUND_GREEN),
        ("MATCHED", stats.get("matched", 0), MATCHED_GOLD),
        ("RESOLVED", stats.get("resolved", 0), CLAIMED_GRAY),
    ]

    # 2x2 grid
    card_w = (LEFT_PANEL_W - 36) // 2
    card_h = 70
    for idx, (label, value, color) in enumerate(card_data):
        col = idx % 2
        row = idx // 2
        cx = x + col * (card_w + 8)
        cy = y + row * (card_h + 8)
        card_rect = pygame.Rect(cx, cy, card_w, card_h)
        card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
        card_surf.fill((30, 35, 44, 240))
        surface.blit(card_surf, (cx, cy))
        pygame.draw.rect(surface, BORDER, card_rect, 1)

        num_txt = fonts["title"].render(str(value), True, color)
        surface.blit(num_txt, (cx + 10, cy + 10))
        lbl_txt = fonts["small"].render(label, True, TEXT_DIM)
        surface.blit(lbl_txt, (cx + 10, cy + card_h - 22))

    y += 2 * (card_h + 8) + 16

    # Top building
    tb_label = fonts["small"].render("// TOP LOCATION", True, BLUE)
    surface.blit(tb_label, (x, y))
    y += 16
    top_b_id = stats.get("top_building", "N/A")
    top_b = next((b for b in NTU_BUILDINGS if b["id"] == top_b_id), None)
    top_b_name = top_b["name"] if top_b else top_b_id
    tb_val = fonts["normal"].render(top_b_name[:30], True, TEXT_DARK)
    surface.blit(tb_val, (x, y))
    y += 26

    # Top category
    tc_label = fonts["small"].render("// TOP CATEGORY", True, BLUE)
    surface.blit(tc_label, (x, y))
    y += 16
    tc_val = fonts["normal"].render(stats.get("top_category", "N/A"), True, TEXT_DARK)
    surface.blit(tc_val, (x, y))
    y += 26

    # Match rate
    mr_label = fonts["small"].render("// MATCH RATE", True, BLUE)
    surface.blit(mr_label, (x, y))
    y += 16
    rate = stats.get("match_rate", 0)
    mr_val = fonts["normal"].render(f"{rate}%", True, BLUE)
    surface.blit(mr_val, (x, y))
    y += 20
    bar_w = LEFT_PANEL_W - 40
    ScoreBar(fonts["small"]).draw(surface, x, y, bar_w, rate / 100, h=12)
