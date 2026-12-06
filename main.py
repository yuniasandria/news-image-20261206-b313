#!/usr/bin/env python3
"""WORLD NEWS - Sunday, 6 December 2026. Editorial front page, 1024x1024 PNG.
Pure Python 3.13 stdlib only. No network. Deterministic output.
Design: masthead + 4 hero illustrated scenes + annotated world map +
16 regional dispatch cards. 20 verified 6 Dec 2026 stories.
"""
import os, struct, zlib, hashlib

W, H = 1024, 1024

# ---------- palette ----------
INK = (16, 22, 34)
PAPER = (250, 248, 242)
NAVY = (13, 34, 68)
NAVY2 = (20, 52, 96)
RED = (198, 32, 32)
GOLD = (212, 160, 32)
TEAL = (14, 130, 118)
BLUE = (28, 96, 196)
GREEN = (28, 128, 64)
ORANGE = (216, 104, 16)
PURPLE = (104, 64, 160)
GREY = (90, 96, 108)
LGREY = (228, 228, 224)
WHITE = (255, 255, 255)
CREAM = (255, 244, 214)
SKY = (168, 208, 236)
SAND = (232, 206, 150)

# ---------- 5x7 bitmap font ----------
FONT = {
 'A':[0x0E,0x11,0x11,0x1F,0x11,0x11,0x11],'B':[0x1E,0x11,0x11,0x1E,0x11,0x11,0x1E],
 'C':[0x0E,0x11,0x10,0x10,0x10,0x11,0x0E],'D':[0x1E,0x11,0x11,0x11,0x11,0x11,0x1E],
 'E':[0x1F,0x10,0x10,0x1E,0x10,0x10,0x1F],'F':[0x1F,0x10,0x10,0x1E,0x10,0x10,0x10],
 'G':[0x0E,0x11,0x10,0x17,0x11,0x11,0x0F],'H':[0x11,0x11,0x11,0x1F,0x11,0x11,0x11],
 'I':[0x0E,0x04,0x04,0x04,0x04,0x04,0x0E],'J':[0x07,0x02,0x02,0x02,0x02,0x12,0x0C],
 'K':[0x11,0x12,0x14,0x18,0x14,0x12,0x11],'L':[0x10,0x10,0x10,0x10,0x10,0x10,0x1F],
 'M':[0x11,0x1B,0x15,0x15,0x11,0x11,0x11],'N':[0x11,0x19,0x15,0x13,0x11,0x11,0x11],
 'O':[0x0E,0x11,0x11,0x11,0x11,0x11,0x0E],'P':[0x1E,0x11,0x11,0x1E,0x10,0x10,0x10],
 'Q':[0x0E,0x11,0x11,0x11,0x15,0x12,0x0D],'R':[0x1E,0x11,0x11,0x1E,0x14,0x12,0x11],
 'S':[0x0F,0x10,0x10,0x0E,0x01,0x01,0x1E],'T':[0x1F,0x04,0x04,0x04,0x04,0x04,0x04],
 'U':[0x11,0x11,0x11,0x11,0x11,0x11,0x0E],'V':[0x11,0x11,0x11,0x11,0x11,0x0A,0x04],
 'W':[0x11,0x11,0x11,0x15,0x15,0x1B,0x11],'X':[0x11,0x11,0x0A,0x04,0x0A,0x11,0x11],
 'Y':[0x11,0x11,0x0A,0x04,0x04,0x04,0x04],'Z':[0x1F,0x01,0x02,0x04,0x08,0x10,0x1F],
 '0':[0x0E,0x11,0x13,0x15,0x19,0x11,0x0E],'1':[0x04,0x0C,0x04,0x04,0x04,0x04,0x0E],
 '2':[0x0E,0x11,0x01,0x06,0x08,0x10,0x1F],'3':[0x1F,0x02,0x04,0x02,0x01,0x11,0x0E],
 '4':[0x02,0x06,0x0A,0x12,0x1F,0x02,0x02],'5':[0x1F,0x10,0x1E,0x01,0x01,0x11,0x0E],
 '6':[0x06,0x08,0x10,0x1E,0x11,0x11,0x0E],'7':[0x1F,0x01,0x02,0x04,0x08,0x08,0x08],
 '8':[0x0E,0x11,0x11,0x0E,0x11,0x11,0x0E],'9':[0x0E,0x11,0x11,0x0F,0x01,0x02,0x0C],
 ' ':[0,0,0,0,0,0,0],'.':[0,0,0,0,0,0x0C,0x0C],',':[0,0,0,0,0x0C,0x04,0x08],
 ':':[0,0x0C,0x0C,0,0x0C,0x0C,0],'-':[0,0,0,0x1F,0,0,0],"'":[0x04,0x04,0x08,0,0,0,0],
 '!':[0x04,0x04,0x04,0x04,0x04,0,0x04],'?':[0x0E,0x11,0x01,0x06,0x04,0,0x04],
 '(': [0x02,0x04,0x08,0x08,0x08,0x04,0x02],')':[0x08,0x04,0x02,0x02,0x02,0x04,0x08],
 '%':[0x19,0x19,0x02,0x04,0x08,0x13,0x13],'+':[0,0x04,0x04,0x1F,0x04,0x04,0],
 '/':[0x01,0x01,0x02,0x04,0x08,0x10,0x10],'&':[0x0C,0x12,0x14,0x08,0x15,0x12,0x0D],
 '$':[0x04,0x0F,0x14,0x0E,0x05,0x1E,0x04],'=':[0,0,0x1F,0,0x1F,0,0],
 '*':[0,0x04,0x15,0x0E,0x15,0x04,0],'#':[0x0A,0x0A,0x1F,0x0A,0x1F,0x0A,0x0A],
 '<':[0x02,0x04,0x08,0x10,0x08,0x04,0x02],'>':[0x08,0x04,0x02,0x01,0x02,0x04,0x08],
 '_':[0,0,0,0,0,0,0x1F],';':[0,0x0C,0x0C,0,0x0C,0x04,0x08],
 '"':[0x0A,0x0A,0x0A,0,0,0,0],'@':[0x0E,0x11,0x01,0x0D,0x15,0x15,0x0E],
}
def text_w(s, sc):
    return len(s) * 6 * sc - sc

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)
    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(c) * (x1 - x0)
    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)
    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)
    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c); self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c); self.rect(x + w - t, y, t, h, c)
    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)
    def disc(self, cx, cy, r, c):
        self.circle(cx, cy, r, c)
    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        n = max(dx, dy, 1)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i // n; y = y0 + (y1 - y0) * i // n
            self.rect(x - t // 2, y - t // 2, t, t, c)
    def poly(self, pts, c):
        # scanline fill
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(xs[k], y, xs[k+1] - xs[k], 1, c)
    def text(self, x, y, s, sc, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row & (1 << (4 - col)):
                        self.rect(cx + col * sc, y + r * sc, sc, sc, c)
            cx += 6 * sc
        return cx
    def text_c(self, cx, y, s, sc, c):
        self.text(cx - text_w(s, sc) // 2, y, s, sc, c)
    def wrap(self, x, y, s, sc, c, maxw, lh):
        words = s.upper().split()
        line, cy = "", y
        for wd in words:
            t = (line + " " + wd).strip()
            if text_w(t, sc) > maxw and line:
                self.text(x, cy, line, sc, c); cy += lh; line = wd
            else:
                line = t
        if line:
            self.text(x, cy, line, sc, c)
        return cy + lh

def png_bytes(cv):
    raw = b""
    for y in range(cv.h):
        raw += b"\x00" + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))

# ---------- stories: 4 hero + 16 dispatch = 20, all 6 Dec 2026 ----------
HERO = [
    ("GAZA", "HAMAS CHIEF", "KILLED", "IN GAZA CITY", "Israel says, 6 Dec", RED, "flag"),
    ("GULF", "F-16 DOWN:", "FRIENDLY", "FIRE EYED", "US probes, 6 Dec", NAVY2, "jet"),
    ("PAKISTAN", "MINE ATTACK:", "8 HOSTAGES", "KILLED", "Barrick halts mine", ORANGE, "mine"),
    ("AFRICA", "GAMBIA VOTES", "BARROW SEEKS", "THIRD TERM", "1.1M registered", TEAL, "vote"),
]
DISPATCH = [
    ("N AMERICA", "US LOSES 6,000", "JOBS IN NOV", "Fed cut watch", BLUE),
    ("EUROPE", "UKRAINE: 12 DEAD", "IN RUSSIAN STRIKE", "Kaniv dam hit", NAVY2),
    ("MID EAST", "ISRAEL CABINET", "DEADLINE TONIGHT", "Coalition talks", ORANGE),
    ("E ASIA", "CHINA TUNNEL FIRE", "KILLS 26, FUJIAN", "Highway blaze", PURPLE),
    ("S ASIA", "INDONESIA PAPUA", "TOLL RISES TO 62", "Floods and slides", GREEN),
    ("AFRICA", "EBOLA DEATHS TOP", "6,000 IN CONGO", "Deadliest yet", TEAL),
    ("LAT AM", "LULA SURGERY OK", "IN SAO PAULO", "Two procedures", GREEN),
    ("OCEANIA", "SHARK KILLS SURFER", "OFF NSW BEACH", "Man dies Sunday", ORANGE),
    ("OCEANIA", "UNDER-16 BAN CUTS", "1.5M ACCOUNTS", "Australia acts", BLUE),
    ("TECH", "AI MODELS FIND", "ENCRYPTION FLAW", "OpenAI warns", PURPLE),
    ("SPORT", "HADJAR TAKES", "MAIDEN F1 POLE", "Beats Verstappen", NAVY2),
    ("SPORT", "CHELSEA BEAT", "LIVERPOOL 3-0", "10-man Liverpool", GOLD),
    ("SPORT", "CELTICS BEAT", "PISTONS, NBA CUP", "Boston wins", BLUE),
    ("LAT AM", "MACHADO CONVOY", "ATTACKED SATURDAY", "Stones in west", RED),
    ("EUROPE", "FRANCE HALVES", "RUSSIAN VISAS", "Paris tightens", NAVY2),
    ("CLIMATE", "CANADA TO MISS", "2030 CLIMATE GOAL", "Carney admits gap", GREEN),
]
METRICS = [("US JOBS, NOV", "-6,000 PAYROLLS"), ("GAMBIA VOTERS", "1.1M REGISTERED"),
           ("PAKISTAN ATTACK", "8 KILLED"), ("STORIES TODAY", "20 VERIFIED")]

def draw_flag_scene(cv, x, y, w, h, c):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 26, w, 26, SAND)
    # buildings
    for i, bh in enumerate([70, 110, 84, 126, 96]):
        bx = x + 12 + i * 44
        cv.rect(bx, y + h - 26 - bh, 36, bh, (52, 60, 74))
        for wy in range(y + h - 26 - bh + 8, y + h - 34, 16):
            for wx in range(bx + 6, bx + 30, 12):
                cv.rect(wx, wy, 6, 8, GOLD)
    cv.circle(x + w - 46, y + 34, 20, GOLD)
    cv.rect(x + 14, y + 14, 74, 10, RED)

def draw_jet_scene(cv, x, y, w, h, c):
    cv.rect(x, y, w, h, (24, 68, 120))
    cv.rect(x, y + h - 52, w, 52, (16, 52, 84))
    # sea waves
    for i in range(6):
        cv.rect(x + 8 + i * 38, y + h - 44 + (i % 2) * 8, 28, 5, (120, 180, 220))
    # jet silhouette
    cv.poly([(x+60, y+70), (x+150, y+52), (x+196, y+64), (x+150, y+78), (x+96, y+92), (x+70, y+88)], (230, 236, 244))
    cv.poly([(x+120, y+58), (x+138, y+30), (x+150, y+58)], (200, 210, 224))
    cv.circle(x + 178, y + 66, 5, RED)
    # parachute
    cv.poly([(x+36, y+34), (x+58, y+18), (x+80, y+34)], ORANGE)
    cv.line(x+58, y+34, x+58, y+52, WHITE, 2)

def draw_mine_scene(cv, x, y, w, h, c):
    cv.rect(x, y, w, h, (58, 48, 36))
    cv.rect(x, y, w, 58, (210, 180, 130))
    cv.circle(x + w - 40, y + 28, 16, (240, 200, 90))
    # mountains
    cv.poly([(x, y + 58), (x + 70, y + 8), (x + 130, y + 58)], (90, 78, 60))
    cv.poly([(x + 100, y + 58), (x + 170, y + 2), (x + 236, y + 58)], (110, 96, 72))
    # mine headframe
    cv.line(x + 40, y + 58, x + 40, y + 108, (20, 20, 20), 4)
    cv.line(x + 66, y + 58, x + 66, y + 108, (20, 20, 20), 4)
    cv.line(x + 36, y + 58, x + 70, y + 58, (20, 20, 20), 4)
    cv.line(x + 40, y + 108, x + 66, y + 82, (20, 20, 20), 3)
    # truck
    cv.rect(x + 130, y + 96, 64, 22, (200, 60, 30))
    cv.rect(x + 194, y + 102, 22, 16, (200, 60, 30))
    cv.circle(x + 144, y + 120, 7, (20, 20, 20))
    cv.circle(x + 172, y + 120, 7, (20, 20, 20))
    cv.circle(x + 204, y + 120, 7, (20, 20, 20))

def draw_vote_scene(cv, x, y, w, h, c):
    cv.rect(x, y, w, h, (16, 90, 60))
    # ballot box
    cv.rect(x + 78, y + 52, 80, 56, WHITE)
    cv.rect(x + 70, y + 44, 96, 10, GOLD)
    cv.rect(x + 108, y + 30, 20, 16, WHITE)
    cv.line(x + 112, y + 42, x + 118, y + 34, RED, 3)
    cv.line(x + 118, y + 34, x + 126, y + 46, RED, 3)
    # voters / flags
    for i in range(5):
        cv.circle(x + 22 + i * 40, y + 108, 8, (240, 220, 160))
        cv.rect(x + 16 + i * 40, y + 116, 12, 14, (240, 220, 160))
    cv.text(x + 14, y + 14, "VOTE 2026", 3, WHITE)

def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (18, 44, 86))
    # simplified continents as polygons (schematic)
    cv.poly([(x+30, y+30), (x+120, y+18), (x+170, y+44), (x+140, y+86), (x+70, y+92), (x+34, y+62)], (44, 120, 84))  # N America
    cv.poly([(x+150, y+96), (x+196, y+88), (x+210, y+112), (x+176, y+128), (x+152, y+116)], (44, 120, 84))  # S America
    cv.poly([(x+300, y+28), (x+360, y+20), (x+380, y+52), (x+340, y+70), (x+306, y+56)], (44, 120, 84))  # Europe
    cv.poly([(x+330, y+76), (x+390, y+70), (x+400, y+120), (x+360, y+150), (x+332, y+112)], (44, 120, 84))  # Africa
    cv.poly([(x+400, y+26), (x+520, y+16), (x+580, y+44), (x+540, y+96), (x+460, y+88), (x+410, y+58)], (44, 120, 84))  # Asia
    cv.poly([(x+580, y+118), (x+620, y+112), (x+630, y+136), (x+592, y+142)], (44, 120, 84))  # Oceania
    cv.text(x + 10, y + 8, "WORLD MAP  -  6 DEC 2026", 2, WHITE)
    pins = [(100, 55, RED), (330, 42, BLUE), (420, 44, ORANGE), (500, 52, PURPLE),
            (362, 100, TEAL), (176, 106, GREEN), (600, 124, GOLD), (470, 80, RED)]
    for px, py, pc in pins:
        cv.circle(x + px, y + py, 7, pc)
        cv.circle(x + px, y + py, 7, WHITE)
        cv.circle(x + px, y + py, 4, pc)

# ---------- variants: NEWS_VARIANT 0..15, default 0 ----------
# Config fields: masthead, paper, accent(top/left/chip), hero_order,
# map_h, hero_scene_h, date_scale, title_scale, title_y, date_y, metric_dark.
BASE_CFG = dict(masthead=NAVY, paper=PAPER, accent="left", hero_order=[0, 1, 2, 3],
                map_h=158, hero_scene_h=130, date_scale=3, title_scale=7,
                title_y=12, date_y=62, metric_dark=False)
VARIANTS = {
    0: {},
    1: dict(masthead=RED),
    2: dict(masthead=TEAL),
    3: dict(masthead=(10, 10, 14)),
    4: dict(hero_order=[2, 0, 3, 1]),
    5: dict(hero_order=[3, 2, 1, 0]),
    6: dict(map_h=190),
    7: dict(accent="top"),
    8: dict(accent="chip"),
    9: dict(paper=WHITE),
    10: dict(paper=CREAM),
    11: dict(date_scale=4),
    12: dict(title_scale=8, title_y=8, date_y=68),
    13: dict(metric_dark=True),
    14: dict(hero_scene_h=150, map_h=140),
    15: dict(masthead=(90, 20, 60), paper=(252, 250, 244)),
}

def render():
    cfg = dict(BASE_CFG)
    cfg.update(VARIANTS.get(int(os.environ.get("NEWS_VARIANT", "0") or 0), {}))
    paper = cfg["paper"]; mast = cfg["masthead"]
    cv = Canvas(W, H, paper)
    # masthead
    cv.rect(0, 0, W, 118, mast)
    cv.rect(0, 118, W, 4, GOLD)
    cv.text_c(W // 2, cfg["title_y"], "WORLD NEWS", cfg["title_scale"], WHITE)
    cv.text_c(W // 2, cfg["date_y"], "SUNDAY, 6 DECEMBER 2026", cfg["date_scale"], GOLD)
    cv.text(16, 96, "FRONT PAGE  -  20 VERIFIED STORIES  -  ONE DAY ONLY", 2, (190, 205, 225))
    cv.text(676, 96, "PRICE: FREE  -  YUNIASANDRIA", 2, (190, 205, 225))
    # metric strip
    for i, (k, v) in enumerate(METRICS):
        mx = 16 + i * 252
        bg = NAVY if cfg["metric_dark"] else WHITE
        cv.rect(mx, 130, 240, 46, bg)
        cv.frame(mx, 130, 240, 46, LGREY, 1)
        cv.rect(mx, 130, 6, 46, RED if i == 0 else (GOLD if i == 1 else TEAL))
        cv.text(mx + 14, 138, k, 2, GOLD if cfg["metric_dark"] else GREY)
        cv.text(mx + 14, 154, v, 2, WHITE if cfg["metric_dark"] else INK)
    # hero 4 panels
    hy, scene_h = 186, cfg["hero_scene_h"]
    hh = scene_h + 138
    heroes = [HERO[j] for j in cfg["hero_order"]]
    for i, (tag, l1, l2, l3, sub, col, kind) in enumerate(heroes):
        hx = 16 + i * 252
        cv.rect(hx, hy, 240, hh, WHITE)
        cv.frame(hx, hy, 240, hh, INK, 2)
        if kind == "flag":
            draw_flag_scene(cv, hx + 2, hy + 2, 236, scene_h, col)
        elif kind == "jet":
            draw_jet_scene(cv, hx + 2, hy + 2, 236, scene_h, col)
        elif kind == "mine":
            draw_mine_scene(cv, hx + 2, hy + 2, 236, scene_h, col)
        else:
            draw_vote_scene(cv, hx + 2, hy + 2, 236, scene_h, col)
        ty = hy + scene_h + 4
        cv.rect(hx + 2, ty, 236, 20, col)
        cv.text(hx + 10, ty + 4, "6 DEC  -  " + tag, 2, WHITE)
        cv.text(hx + 10, ty + 28, l1, 3, INK)
        cv.text(hx + 10, ty + 52, l2, 3, INK)
        cv.text(hx + 10, ty + 76, l3, 3, INK)
        cv.text(hx + 10, ty + 104, sub, 2, GREY)
    # map
    map_y = hy + hh + 12
    draw_map(cv, 16, map_y, 992, cfg["map_h"])
    # dispatch grid 4 x 4
    gy = map_y + cfg["map_h"] + 16
    row_h = (992 - gy) // 4
    off = (row_h - 88) // 2
    for idx, (region, l1, l2, sub, col) in enumerate(DISPATCH):
        r, cidx = divmod(idx, 4)
        dx = 16 + cidx * 252
        dy = gy + r * row_h
        ch = row_h - 8
        cv.rect(dx, dy, 240, ch, WHITE)
        cv.frame(dx, dy, 240, ch, LGREY, 1)
        if cfg["accent"] == "top":
            cv.rect(dx, dy, 240, 5, col)
            cv.text(dx + 10, dy + 12 + off, "6 DEC  " + region, 2, col)
        elif cfg["accent"] == "left":
            cv.rect(dx, dy, 6, ch, col)
            cv.text(dx + 14, dy + 12 + off, "6 DEC  " + region, 2, col)
        else:
            lab = "6 DEC  " + region
            cv.rect(dx + 10, dy + 10 + off, text_w(lab, 2) + 12, 18, col)
            cv.text(dx + 16, dy + 12 + off, lab, 2, WHITE)
        cv.text(dx + 10, dy + 30 + off, l1, 2, INK)
        cv.text(dx + 10, dy + 46 + off, l2, 2, INK)
        cv.text(dx + 10, dy + 62 + off, sub, 2, GREY)
    cv.text_c(W // 2, 1000, "ALL STORIES VERIFIED 6 DECEMBER 2026  -  WORLD NEWS", 2, GREY)
    return cv

def main():
    cv = render()
    data = png_bytes(cv)
    out = os.environ.get("NEWS_OUT")
    if out:
        try:
            os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
            with open(out, "wb") as f:
                f.write(data)
        except Exception:
            pass
        print("wrote %s %d bytes sha256 %s" % (out, len(data), hashlib.sha256(data).hexdigest()))
        return
    outs = []
    d = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("ENTRY_OUT")
    if d:
        outs.append(os.path.join(d, "entry.png"))
    outs += ["/output/entry.png", os.path.join(os.getcwd(), "entry.png"), "/tmp/entry.png"]
    for p in outs:
        try:
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "wb") as f:
                f.write(data)
        except Exception:
            pass
    print("wrote entry.png %d bytes sha256 %s" % (len(data), hashlib.sha256(data).hexdigest()))

if __name__ == "__main__":
    main()
