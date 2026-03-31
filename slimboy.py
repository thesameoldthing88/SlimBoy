"""
SlimBoy - A Street Corner Production
A polished pygame platformer featuring a slimy green protagonist.
"""

import pygame
import sys
import math
import random
import json
import os

pygame.init()

# ── Constants ──────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 800, 600
FPS = 60
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(SCRIPT_DIR, "slimboy_save.json")

# Physics
GRAVITY          = 0.65
MAX_FALL         = 18.0
RUN_SPEED        = 5.5
RUN_ACCEL        = 1.8
FRICTION         = 0.72
AIR_FRICTION     = 0.88
JUMP_FORCE       = -13.2
WALL_JUMP_X      = 7.5
WALL_JUMP_Y      = -13.2
NORMAL_SLIDE_MAX = 4.5   # fast slide on normal walls
SLIME_SLIDE_MAX  = 0.4   # barely moves on slime walls
SLIME_CLIMB_V    = -2.5  # speed when climbing slime wall
BLOB_JUMP_MULT   = 0.72
BLOB_SPEED_MULT  = 0.60

# Colors
BLACK      = (0,   0,   0)
WHITE      = (255, 255, 255)
GRAY       = (90,  90,  90)
DARK_GRAY  = (55,  55,  55)
BG_COL     = (18,  22,  18)
DARK_BG    = (8,   8,   14)
GREEN      = (60,  200,  60)
LIME       = (120, 255,  60)
DARK_GREEN = (20,  80,   20)
SLIME_COL  = (80,  200,  80)
SLIME_WALL_COL = (40, 160,  40)
GOLD       = (255, 215,   0)
YELLOW     = (255, 240,  80)
RED        = (220,  40,  40)
ORANGE     = (255, 140,   0)
PURPLE     = (160,  60, 200)
LIGHT_PURPLE=(200, 120, 255)
SAW_COL    = (210, 210, 210)
SAW_HUB    = (160, 160, 160)
SPIKE_COL  = (180, 180, 200)
BOOST_COL  = (80,  255, 120)
WIND_COL   = (120, 200, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("SlimBoy")
clock = pygame.time.Clock()

# Fonts
try:
    font_sm  = pygame.font.SysFont("monospace", 16, bold=True)
    font_med = pygame.font.SysFont("monospace", 22, bold=True)
    font_lg  = pygame.font.SysFont("monospace", 42, bold=True)
    font_xl  = pygame.font.SysFont("monospace", 64, bold=True)
except Exception:
    font_sm  = pygame.font.Font(None, 18)
    font_med = pygame.font.Font(None, 24)
    font_lg  = pygame.font.Font(None, 44)
    font_xl  = pygame.font.Font(None, 68)


# ── Save / Settings ────────────────────────────────────────────────────────
class Settings:
    def __init__(self):
        self.shake  = True
        self.ghosts = True
        self.trail  = True

class SaveData:
    def __init__(self):
        self.best_times: dict   = {}   # str(level_index) -> ms
        self.settings           = Settings()
        self.dark_unlocked: bool= False

    def load(self):
        if not os.path.exists(SAVE_PATH):
            return
        try:
            with open(SAVE_PATH, "r") as f:
                d = json.load(f)
            self.best_times    = d.get("best_times", {})
            self.dark_unlocked = d.get("dark_unlocked", False)
            s = d.get("settings", {})
            self.settings.shake  = s.get("shake",  True)
            self.settings.ghosts = s.get("ghosts", True)
            self.settings.trail  = s.get("trail",  True)
        except Exception:
            pass

    def save(self):
        d = {
            "best_times":     self.best_times,
            "dark_unlocked":  self.dark_unlocked,
            "settings": {
                "shake":  self.settings.shake,
                "ghosts": self.settings.ghosts,
                "trail":  self.settings.trail,
            }
        }
        try:
            with open(SAVE_PATH, "w") as f:
                json.dump(d, f, indent=2)
        except Exception:
            pass

SAVE = SaveData()
SAVE.load()


# ── Level Data ─────────────────────────────────────────────────────────────
LEVELS = [
    # ── Level 1: The Drain ──────────────────────────────────────────────────
    {
        "name": "The Drain",
        "dark": False,
        "platforms": [
            pygame.Rect(0,   568, 800, 32),   # floor
            pygame.Rect(0,   0,   16,  600),  # left wall
            pygame.Rect(784, 0,   16,  600),  # right wall
            pygame.Rect(80,  450, 130, 16),   # step 1
            pygame.Rect(240, 375, 130, 16),   # step 2
            pygame.Rect(420, 300, 130, 16),   # step 3
            pygame.Rect(580, 220, 130, 16),   # step 4
            pygame.Rect(330, 140, 100, 16),   # near top
            pygame.Rect(160, 270, 80,  16),   # side platform
        ],
        "slime_walls": [
            pygame.Rect(500, 340, 16, 160),   # vertical slime wall mid-level
        ],
        "boost_pads": [
            {"rect": pygame.Rect(85, 434, 60, 12), "power": 16.0},
        ],
        "moving_platforms": [],
        "saws": [
            {"pos": (200, 543), "radius": 18, "orbit": None},
            {"pos": (380, 543), "radius": 18, "orbit": None},
        ],
        "lasers": [],
        "crushers": [],
        "spikes": [],
        "wind_zones": [
            {"rect": pygame.Rect(550, 420, 120, 120), "force": (-0.8, 0.0)},
        ],
        "goal": (700, 80),
        "start": (40, 520),
    },
    # ── Level 2: The Pipes ──────────────────────────────────────────────────
    {
        "name": "The Pipes",
        "dark": False,
        "platforms": [
            pygame.Rect(0,   568, 800, 32),
            pygame.Rect(0,   0,   16,  600),
            pygame.Rect(784, 0,   16,  600),
            pygame.Rect(0,   0,  800,  16),   # ceiling
            pygame.Rect(60,  480, 100, 16),
            pygame.Rect(240, 420, 16,  160),  # left pipe wall
            pygame.Rect(360, 420, 16,  160),  # right pipe wall
            pygame.Rect(450, 350, 120, 16),
            pygame.Rect(600, 270, 100, 16),
            pygame.Rect(200, 220, 120, 16),
            pygame.Rect(360, 140, 100, 16),
            pygame.Rect(530, 90,  120, 16),
        ],
        "slime_walls": [
            pygame.Rect(240, 260, 16, 160),
            pygame.Rect(360, 260, 16, 160),
        ],
        "boost_pads": [],
        "moving_platforms": [
            {"rect": pygame.Rect(430, 470, 90, 14), "waypoints": [(430,470),(560,470)], "speed": 2.2},
            {"rect": pygame.Rect(150, 310, 90, 14), "waypoints": [(150,310),(310,310)], "speed": 1.8},
            {"rect": pygame.Rect(450, 195, 80, 14), "waypoints": [(450,195),(550,195)], "speed": 2.5},
        ],
        "saws": [
            {"pos": (120, 543), "radius": 18, "orbit": None},
            {"pos": (310, 543), "radius": 18, "orbit": None},
            {"pos": (520, 400), "radius": 18, "orbit": None},
        ],
        "lasers": [
            {"p1": (400, 350), "p2": (400, 200), "on_time": 80, "off_time": 50},
            {"p1": (200, 220), "p2": (340, 220), "on_time": 60, "off_time": 60},
            {"p1": (530, 90),  "p2": (650, 90),  "on_time": 70, "off_time": 45},
        ],
        "crushers": [
            {"rect": pygame.Rect(600, 180, 80, 20), "travel": 80, "period": 130},
        ],
        "spikes": [],
        "wind_zones": [],
        "goal": (680, 58),
        "start": (40, 520),
    },
    # ── Level 3: The Vat ────────────────────────────────────────────────────
    {
        "name": "The Vat",
        "dark": False,
        "platforms": [
            pygame.Rect(0,   568, 800, 32),
            pygame.Rect(0,   0,   16,  600),
            pygame.Rect(784, 0,   16,  600),
            pygame.Rect(0,   0,  800,  16),
            pygame.Rect(80,  490, 100, 16),
            pygame.Rect(250, 430, 80,  16),
            # Blob gap: ceiling 408, floor 428 => 20px gap
            pygame.Rect(380, 408, 80,  14),  # low ceiling
            pygame.Rect(380, 428, 80,  14),  # floor of gap (they jump over it anyway)
            pygame.Rect(500, 380, 90,  16),
            pygame.Rect(620, 310, 100, 16),
            pygame.Rect(450, 230, 80,  16),
            pygame.Rect(280, 160, 80,  16),
            pygame.Rect(120, 90,  80,  16),
        ],
        "slime_walls": [
            pygame.Rect(200, 90,  16, 300),  # long vertical climb
            pygame.Rect(680, 100, 16, 280),
        ],
        "boost_pads": [
            {"rect": pygame.Rect(85, 474, 60, 12), "power": 15.0},
        ],
        "moving_platforms": [
            {"rect": pygame.Rect(320, 280, 80, 14), "waypoints": [(320,280),(460,280)], "speed": 2.0},
        ],
        "saws": [
            {"pos": (400, 540), "radius": 20,
             "orbit": {"cx": 400, "cy": 540, "r": 80, "speed": 0.03}},
            {"pos": (600, 400), "radius": 20,
             "orbit": {"cx": 620, "cy": 370, "r": 60, "speed": -0.035}},
            {"pos": (350, 200), "radius": 18,
             "orbit": {"cx": 370, "cy": 210, "r": 55, "speed": 0.04}},
        ],
        "lasers": [
            {"p1": (500, 380), "p2": (620, 380), "on_time": 60, "off_time": 50},
            {"p1": (280, 160), "p2": (400, 160), "on_time": 55, "off_time": 55},
        ],
        "crushers": [
            {"rect": pygame.Rect(450, 220, 70, 20), "travel": 60, "period": 110},
            {"rect": pygame.Rect(620, 300, 70, 20), "travel": 70, "period": 120},
        ],
        "spikes": [
            {"rect": pygame.Rect(250, 414, 80, 14), "dir": "down"},  # ceiling spikes in blob section
            {"rect": pygame.Rect(550, 554, 60, 14), "dir": "up"},
        ],
        "wind_zones": [
            {"rect": pygame.Rect(0,   200, 200, 300), "force": (0.0, -0.5)},
            {"rect": pygame.Rect(600, 100, 180, 280), "force": (-0.6, 0.0)},
        ],
        "goal": (160, 58),
        "start": (40, 520),
    },
    # ── Dark World 1: Dark Drain ─────────────────────────────────────────────
    {
        "name": "Dark Drain",
        "dark": True,
        "platforms": [
            pygame.Rect(0,   568, 800, 32),
            pygame.Rect(0,   0,   16,  600),
            pygame.Rect(784, 0,   16,  600),
            pygame.Rect(80,  450, 130, 16),
            pygame.Rect(240, 375, 130, 16),
            pygame.Rect(420, 300, 130, 16),
            pygame.Rect(580, 220, 130, 16),
            pygame.Rect(330, 140, 100, 16),
            pygame.Rect(160, 270, 80,  16),
        ],
        "slime_walls": [
            pygame.Rect(500, 340, 16, 160),
        ],
        "boost_pads": [
            {"rect": pygame.Rect(85, 434, 60, 12), "power": 16.0},
        ],
        "moving_platforms": [],
        "saws": [
            {"pos": (200, 543), "radius": 20, "orbit": None},
            {"pos": (380, 543), "radius": 20, "orbit": None},
            {"pos": (300, 440), "radius": 16, "orbit": None},
            {"pos": (460, 360), "radius": 16, "orbit": None},
        ],
        "lasers": [
            {"p1": (80,  450), "p2": (210, 450), "on_time": 50, "off_time": 30},
        ],
        "crushers": [],
        "spikes": [
            {"rect": pygame.Rect(245, 361, 120, 14), "dir": "up"},
            {"rect": pygame.Rect(585, 206, 120, 14), "dir": "up"},
        ],
        "wind_zones": [
            {"rect": pygame.Rect(550, 420, 120, 120), "force": (-1.2, 0.0)},
        ],
        "goal": (700, 80),
        "start": (40, 520),
    },
    # ── Dark World 2: Dark Pipes ─────────────────────────────────────────────
    {
        "name": "Dark Pipes",
        "dark": True,
        "platforms": [
            pygame.Rect(0,   568, 800, 32),
            pygame.Rect(0,   0,   16,  600),
            pygame.Rect(784, 0,   16,  600),
            pygame.Rect(0,   0,  800,  16),
            pygame.Rect(60,  480, 100, 16),
            pygame.Rect(240, 420, 16,  160),
            pygame.Rect(360, 420, 16,  160),
            pygame.Rect(450, 350, 120, 16),
            pygame.Rect(600, 270, 100, 16),
            pygame.Rect(200, 220, 120, 16),
            pygame.Rect(360, 140, 100, 16),
            pygame.Rect(530, 90,  120, 16),
        ],
        "slime_walls": [
            pygame.Rect(240, 260, 16, 160),
            pygame.Rect(360, 260, 16, 160),
        ],
        "boost_pads": [],
        "moving_platforms": [
            {"rect": pygame.Rect(430, 470, 90, 14), "waypoints": [(430,470),(560,470)], "speed": 3.5},
            {"rect": pygame.Rect(150, 310, 90, 14), "waypoints": [(150,310),(310,310)], "speed": 3.0},
            {"rect": pygame.Rect(450, 195, 80, 14), "waypoints": [(450,195),(550,195)], "speed": 3.8},
        ],
        "saws": [
            {"pos": (120, 543), "radius": 20, "orbit": None},
            {"pos": (310, 543), "radius": 20, "orbit": None},
            {"pos": (520, 400), "radius": 20, "orbit": None},
            {"pos": (420, 310), "radius": 16, "orbit": None},
        ],
        "lasers": [
            {"p1": (400, 350), "p2": (400, 200), "on_time": 55, "off_time": 30},
            {"p1": (200, 220), "p2": (340, 220), "on_time": 45, "off_time": 30},
            {"p1": (530, 90),  "p2": (650, 90),  "on_time": 50, "off_time": 25},
        ],
        "crushers": [
            {"rect": pygame.Rect(600, 180, 80, 20), "travel": 80, "period": 90},
        ],
        "spikes": [
            {"rect": pygame.Rect(455, 336, 110, 14), "dir": "up"},
            {"rect": pygame.Rect(605, 256, 90,  14), "dir": "up"},
        ],
        "wind_zones": [],
        "goal": (680, 58),
        "start": (40, 520),
    },
    # ── Dark World 3: Dark Vat ──────────────────────────────────────────────
    {
        "name": "Dark Vat",
        "dark": True,
        "platforms": [
            pygame.Rect(0,   568, 800, 32),
            pygame.Rect(0,   0,   16,  600),
            pygame.Rect(784, 0,   16,  600),
            pygame.Rect(0,   0,  800,  16),
            pygame.Rect(80,  490, 100, 16),
            pygame.Rect(250, 430, 80,  16),
            pygame.Rect(380, 408, 80,  14),
            pygame.Rect(380, 428, 80,  14),
            pygame.Rect(500, 380, 90,  16),
            pygame.Rect(620, 310, 100, 16),
            pygame.Rect(450, 230, 80,  16),
            pygame.Rect(280, 160, 80,  16),
            pygame.Rect(120, 90,  80,  16),
        ],
        "slime_walls": [
            pygame.Rect(200, 90,  16, 300),
            pygame.Rect(680, 100, 16, 280),
        ],
        "boost_pads": [
            {"rect": pygame.Rect(85, 474, 60, 12), "power": 15.0},
        ],
        "moving_platforms": [
            {"rect": pygame.Rect(320, 280, 80, 14), "waypoints": [(320,280),(460,280)], "speed": 3.2},
        ],
        "saws": [
            {"pos": (400, 540), "radius": 22,
             "orbit": {"cx": 400, "cy": 540, "r": 90, "speed": 0.045}},
            {"pos": (600, 400), "radius": 22,
             "orbit": {"cx": 620, "cy": 370, "r": 70, "speed": -0.05}},
            {"pos": (350, 200), "radius": 20,
             "orbit": {"cx": 370, "cy": 210, "r": 60, "speed": 0.055}},
            {"pos": (200, 300), "radius": 16, "orbit": None},
        ],
        "lasers": [
            {"p1": (500, 380), "p2": (620, 380), "on_time": 45, "off_time": 30},
            {"p1": (280, 160), "p2": (400, 160), "on_time": 40, "off_time": 30},
            {"p1": (120, 90),  "p2": (200, 90),  "on_time": 50, "off_time": 25},
        ],
        "crushers": [
            {"rect": pygame.Rect(450, 220, 70, 20), "travel": 65, "period": 85},
            {"rect": pygame.Rect(620, 300, 70, 20), "travel": 75, "period": 90},
        ],
        "spikes": [
            {"rect": pygame.Rect(250, 414, 80, 14), "dir": "down"},
            {"rect": pygame.Rect(550, 554, 60, 14), "dir": "up"},
            {"rect": pygame.Rect(505, 366, 80, 14), "dir": "up"},
        ],
        "wind_zones": [
            {"rect": pygame.Rect(0,   200, 200, 300), "force": (0.0, -0.7)},
            {"rect": pygame.Rect(600, 100, 180, 280), "force": (-0.9, 0.0)},
        ],
        "goal": (160, 58),
        "start": (40, 520),
    },
]


# ── Particles ──────────────────────────────────────────────────────────────
class SlimeParticle:
    """Death splat or landing puff particle."""
    def __init__(self, x, y, is_puff=False):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(1.5, 5.5) if not is_puff else random.uniform(1, 3)
        self.x  = float(x)
        self.y  = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - (2 if not is_puff else 1)
        self.life     = random.randint(40, 55) if not is_puff else random.randint(15, 25)
        self.max_life = self.life
        self.r        = random.randint(3, 7) if not is_puff else random.randint(2, 4)
        self.color    = GREEN

    def update(self):
        self.vy += 0.28
        self.x  += self.vx
        self.y  += self.vy
        self.vx *= 0.94
        self.life -= 1

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha = int(255 * self.life / self.max_life)
        c = (self.color[0], self.color[1], self.color[2])
        pygame.draw.circle(surf, c, (int(self.x), int(self.y)), max(1, self.r))


class DripParticle:
    """Drip falling from title letters."""
    def __init__(self, x, y):
        self.x  = float(x) + random.uniform(-3, 3)
        self.y  = float(y)
        self.vy = random.uniform(1.5, 4.0)
        self.life = random.randint(40, 80)
        self.max_life = self.life
        self.r  = random.randint(3, 6)
        self.stretch = random.uniform(1.5, 2.5)

    def update(self):
        self.vy += 0.15
        self.y  += self.vy
        self.life -= 1

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha = self.life / self.max_life
        g = int(180 * alpha + 40)
        color = (30, g, 30)
        h = max(2, int(self.r * self.stretch))
        pygame.draw.ellipse(surf, color,
            (int(self.x) - self.r//2, int(self.y) - h//2, self.r, h))


class SlimeSmear:
    """Trail left on walls and floors."""
    def __init__(self, x, y):
        self.x    = x
        self.y    = y
        self.life = 90
        self.max_life = 90
        self.w    = random.randint(6, 14)
        self.h    = random.randint(3,  8)

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha = int(160 * self.life / self.max_life)
        color = (40, min(200, 100 + alpha // 2), 40)
        pygame.draw.ellipse(surf, color,
            (self.x - self.w//2, self.y - self.h//2, self.w, self.h))
        self.life -= 1


# ── Hazard Classes ─────────────────────────────────────────────────────────
class Saw:
    def __init__(self, data):
        self.x, self.y = float(data["pos"][0]), float(data["pos"][1])
        self.radius    = data["radius"]
        self.orbit     = data.get("orbit")
        self.angle     = random.uniform(0, math.pi * 2)
        self.spin      = 0.0

    def update(self):
        self.spin += 0.09
        if self.orbit:
            o = self.orbit
            self.angle += o["speed"]
            self.x = o["cx"] + math.cos(self.angle) * o["r"]
            self.y = o["cy"] + math.sin(self.angle) * o["r"]

    def draw(self, surf):
        cx, cy, r = int(self.x), int(self.y), self.radius
        teeth = 12
        for i in range(teeth):
            a  = self.spin + (2 * math.pi / teeth) * i
            ox = math.cos(a) * r
            oy = math.sin(a) * r
            ix = math.cos(a) * (r * 0.5)
            iy = math.sin(a) * (r * 0.5)
            pygame.draw.line(surf, SAW_HUB,
                (cx + int(ix), cy + int(iy)), (cx + int(ox), cy + int(oy)), 3)
        pygame.draw.circle(surf, SAW_COL, (cx, cy), r, 2)
        pygame.draw.circle(surf, SAW_HUB, (cx, cy), max(2, r // 3))

    def collides(self, rect):
        nx = max(rect.left, min(self.x, rect.right))
        ny = max(rect.top,  min(self.y, rect.bottom))
        return (self.x - nx)**2 + (self.y - ny)**2 < self.radius**2


class Laser:
    def __init__(self, data):
        self.p1       = data["p1"]
        self.p2       = data["p2"]
        self.on_time  = data["on_time"]
        self.off_time = data["off_time"]
        self.timer    = 0
        self.active   = True

    def update(self):
        self.timer += 1
        total = self.on_time + self.off_time
        self.active = (self.timer % total) < self.on_time

    def draw(self, surf):
        if self.active:
            # Glow
            pygame.draw.line(surf, (255, 80, 0),  self.p1, self.p2, 6)
            pygame.draw.line(surf, (255, 200, 0), self.p1, self.p2, 2)
        else:
            pygame.draw.line(surf, (80, 20, 0), self.p1, self.p2, 2)

    def collides(self, rect):
        if not self.active:
            return False
        # Segment vs AABB
        x1, y1 = self.p1
        x2, y2 = self.p2
        # Check if any point of the rect is within 4px of the segment
        # Use bounding-box quick reject, then closest-point test
        lx = min(x1, x2) - 4
        rx = max(x1, x2) + 4
        ty = min(y1, y2) - 4
        by = max(y1, y2) + 4
        if rect.right < lx or rect.left > rx or rect.bottom < ty or rect.top > by:
            return False
        # Closest point on segment to rect center
        cx, cy = rect.centerx, rect.centery
        dx, dy = x2 - x1, y2 - y1
        dlen2  = dx*dx + dy*dy
        if dlen2 == 0:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((cx-x1)*dx + (cy-y1)*dy) / dlen2))
        px = x1 + t * dx
        py = y1 + t * dy
        # Rectangle is ~half-widths from center
        hw = rect.width  / 2 + 4
        hh = rect.height / 2 + 4
        return abs(px - cx) < hw and abs(py - cy) < hh


class Crusher:
    def __init__(self, data):
        self.orig_rect  = data["rect"].copy()
        self.rect       = data["rect"].copy()
        self.travel     = data["travel"]
        self.period     = data["period"]
        self.timer      = 0
        # States: "wait", "slam", "retract"
        self.state      = "wait"
        self.wait_time  = self.period // 2
        self.cy         = float(self.orig_rect.top)
        self.vy         = 0.0

    def update(self):
        self.timer += 1
        bottom_y = self.orig_rect.top + self.travel
        if self.state == "wait":
            if self.timer >= self.wait_time:
                self.state = "slam"
                self.timer = 0
        elif self.state == "slam":
            self.cy += 7.0
            self.rect.top = int(self.cy)
            if self.rect.top >= bottom_y:
                self.cy = float(bottom_y)
                self.rect.top = bottom_y
                self.state = "retract"
                self.timer = 0
        elif self.state == "retract":
            self.cy -= 1.2
            self.rect.top = int(self.cy)
            if self.rect.top <= self.orig_rect.top:
                self.cy = float(self.orig_rect.top)
                self.rect.top = self.orig_rect.top
                self.state = "wait"
                self.timer = 0

    def draw(self, surf):
        color = (180, 60, 60) if self.state == "slam" else (130, 80, 80)
        pygame.draw.rect(surf, color, self.rect)
        pygame.draw.rect(surf, (80, 20, 20), self.rect, 2)

    def collides_kill(self, player_rect):
        """Returns True if the crusher is slamming and hits the player from above."""
        if self.state != "slam":
            return False
        return self.rect.colliderect(player_rect)

    def top_rect(self):
        """A thin rect at the top surface of the crusher, for standing on."""
        return pygame.Rect(self.rect.x, self.rect.y, self.rect.width, 4)


class Spike:
    def __init__(self, data):
        self.rect   = data["rect"]
        self.dir    = data["dir"]   # "up","down","left","right"

    def draw(self, surf):
        r    = self.rect
        n    = max(1, r.width // 10) if self.dir in ("up","down") else max(1, r.height // 10)
        w    = r.width  // n if self.dir in ("up","down") else r.height // n
        pygame.draw.rect(surf, DARK_GRAY, r)
        for i in range(n):
            if self.dir == "up":
                bx = r.x + i * w
                pts = [(bx, r.bottom), (bx + w//2, r.top), (bx + w, r.bottom)]
            elif self.dir == "down":
                bx = r.x + i * w
                pts = [(bx, r.top), (bx + w//2, r.bottom), (bx + w, r.top)]
            elif self.dir == "left":
                by = r.y + i * w
                pts = [(r.right, by), (r.left, by + w//2), (r.right, by + w)]
            else:  # right
                by = r.y + i * w
                pts = [(r.left, by), (r.right, by + w//2), (r.left, by + w)]
            pygame.draw.polygon(surf, SPIKE_COL, pts)

    def collides(self, player_rect):
        return self.rect.colliderect(player_rect)


class WindZone:
    def __init__(self, data):
        self.rect  = data["rect"]
        self.force = data["force"]
        self.anim  = 0.0

    def update(self):
        self.anim += 0.05

    def draw(self, surf):
        # Draw faint tinted overlay
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        s.fill((120, 200, 255, 18))
        surf.blit(s, (self.rect.x, self.rect.y))
        # Directional arrows
        fx, fy = self.force
        angle  = math.atan2(fy, fx)
        rows, cols = 3, 4
        for row in range(rows):
            for col in range(cols):
                ax = self.rect.x + (col + 0.5) * self.rect.width  // cols
                ay = self.rect.y + (row + 0.5) * self.rect.height // rows
                offset = (col + row * 0.5 + self.anim * 3) % 1.0
                ax_off = int(ax + offset * math.cos(angle) * 12)
                ay_off = int(ay + offset * math.sin(angle) * 12)
                tip_x  = int(ax_off + math.cos(angle) * 8)
                tip_y  = int(ay_off + math.sin(angle) * 8)
                alpha  = int(80 + 60 * math.sin(self.anim * 4 + col))
                acol   = (max(0,min(255,WIND_COL[0])),
                           max(0,min(255,WIND_COL[1])),
                           max(0,min(255,WIND_COL[2])))
                pygame.draw.line(surf, acol, (ax_off, ay_off), (tip_x, tip_y), 1)

    def apply(self, player):
        if self.rect.colliderect(player.rect):
            player.vx += self.force[0]
            player.vy += self.force[1]


class BoostPad:
    def __init__(self, data):
        self.rect  = data["rect"]
        self.power = data["power"]
        self.anim  = 0.0

    def update(self):
        self.anim += 0.12

    def draw(self, surf):
        pygame.draw.rect(surf, BOOST_COL, self.rect, border_radius=3)
        pygame.draw.rect(surf, YELLOW,    self.rect, 2, border_radius=3)
        # Upward arrows
        cx = self.rect.centerx
        for i in range(3):
            oy = int(self.rect.top - 6 - i*7 + math.sin(self.anim + i) * 2)
            points = [(cx-4, oy+6), (cx, oy), (cx+4, oy+6)]
            pygame.draw.lines(surf, YELLOW, False, points, 2)


class MovingPlatform:
    def __init__(self, data):
        self.rect      = data["rect"].copy()
        self.waypoints = [list(w) for w in data["waypoints"]]
        self.speed     = data["speed"]
        self.idx       = 0
        self.dx        = 0.0
        self.dy        = 0.0
        self._compute_dir()

    def _compute_dir(self):
        nxt = self.waypoints[(self.idx + 1) % len(self.waypoints)]
        cur = [self.rect.x, self.rect.y]
        dx  = nxt[0] - cur[0]
        dy  = nxt[1] - cur[1]
        dist = math.hypot(dx, dy)
        if dist == 0:
            self.dx = self.dy = 0.0
        else:
            self.dx = dx / dist * self.speed
            self.dy = dy / dist * self.speed

    def update(self):
        self.rect.x += int(self.dx)
        self.rect.y += int(self.dy)
        nxt = self.waypoints[(self.idx + 1) % len(self.waypoints)]
        # Check if we've passed the waypoint
        cx, cy = float(self.rect.x), float(self.rect.y)
        if abs(cx - nxt[0]) < self.speed + 1 and abs(cy - nxt[1]) < self.speed + 1:
            self.rect.x = nxt[0]
            self.rect.y = nxt[1]
            self.idx    = (self.idx + 1) % len(self.waypoints)
            self._compute_dir()

    def draw(self, surf):
        pygame.draw.rect(surf, (100, 180, 100), self.rect, border_radius=3)
        pygame.draw.rect(surf, (60, 120, 60),   self.rect, 2, border_radius=3)


# ── Player ─────────────────────────────────────────────────────────────────
PLAYER_W = 22
PLAYER_H = 28
BLOB_H   = 14

class GhostFrame:
    __slots__ = ("x","y","sx","sy","facing","blob")
    def __init__(self, x, y, sx, sy, facing, blob):
        self.x = x; self.y = y
        self.sx = sx; self.sy = sy
        self.facing = facing; self.blob = blob


class Player:
    def __init__(self, x, y):
        self.start_x = x
        self.start_y = y
        self.reset(x, y)

    def reset(self, x, y):
        self.x   = float(x)
        self.y   = float(y)
        self.vx  = 0.0
        self.vy  = 0.0
        self.on_ground   = False
        self.on_wall     = 0       # -1 left, +1 right, 0 none
        self.on_slime    = False   # touching a slime wall
        self.wall_jump_timer = 0
        self.dead        = False
        self.won         = False
        self.coyote      = 0
        self.jump_buffer = 0
        self.facing      = 1
        self.blob        = False   # blob form
        self.blob_lock   = False   # can't un-blob mid-air
        # Squash/stretch spring
        self.sx          = 1.0    # x scale
        self.sy          = 1.0    # y scale
        self.svx         = 0.0
        self.svy         = 0.0
        # State
        self.prev_vy     = 0.0
        self.prev_on_ground = False
        # Ghost recording
        self.ghost_frames: list[GhostFrame] = []
        # Platform carry
        self.carry_dx = 0
        self.carry_dy = 0

    @property
    def rect(self):
        w = PLAYER_W
        h = BLOB_H if self.blob else PLAYER_H
        return pygame.Rect(int(self.x), int(self.y), w, h)

    @property
    def h(self):
        return BLOB_H if self.blob else PLAYER_H

    def handle_input(self, keys):
        if self.dead or self.won:
            return

        left  = keys[pygame.K_LEFT]  or keys[pygame.K_a]
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        down  = keys[pygame.K_DOWN]  or keys[pygame.K_s]
        jump  = keys[pygame.K_z] or keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]

        # Blob form: hold down while on ground
        if down and self.on_ground:
            if not self.blob:
                self.blob = True
                self.y   += (PLAYER_H - BLOB_H)
        elif self.blob and not down and self.on_ground:
            # Un-blob: move y up to compensate for height change
            self.blob  = False
            self.y    -= (PLAYER_H - BLOB_H)
            # Ensure not stuck in a ceiling
        elif not self.on_ground:
            # Can't blob in air, but keep blob if was already
            pass

        if jump:
            self.jump_buffer = 8

        # Horizontal movement
        if self.wall_jump_timer <= 0:
            spd = RUN_SPEED * (BLOB_SPEED_MULT if self.blob else 1.0)
            if right:
                self.vx += RUN_ACCEL
                self.facing = 1
            elif left:
                self.vx -= RUN_ACCEL
                self.facing = -1
            else:
                self.vx *= (FRICTION if self.on_ground else AIR_FRICTION)
            self.vx = max(-spd, min(spd, self.vx))

        if self.wall_jump_timer > 0:
            self.wall_jump_timer -= 1

        # Jump
        if self.jump_buffer > 0:
            if self.coyote > 0:
                jf = JUMP_FORCE * (BLOB_JUMP_MULT if self.blob else 1.0)
                self.vy = jf
                self.coyote = 0
                self.jump_buffer = 0
                # Jump squash/stretch
                self.sy = 1.45; self.sx = 0.7
                self.svy = 0.0; self.svx = 0.0
            elif self.on_wall != 0:
                self.vy = WALL_JUMP_Y
                self.vx = -self.on_wall * WALL_JUMP_X
                self.wall_jump_timer = 12
                self.on_wall  = 0
                self.on_slime = False
                self.jump_buffer = 0
                self.sy = 1.35; self.sx = 0.75
                self.svy = 0.0; self.svx = 0.0
            # Slime wall climb
            elif self.on_slime and (keys[pygame.K_UP] or keys[pygame.K_w]):
                self.vy = SLIME_CLIMB_V
                self.jump_buffer = 0

        if self.jump_buffer > 0:
            self.jump_buffer -= 1

        # Variable jump: cut on early release
        if not jump and self.vy < -4:
            self.vy *= 0.75

    def update(self, platforms, slime_walls, moving_platforms):
        if self.dead or self.won:
            return

        self.prev_vy       = self.vy
        self.prev_on_ground = self.on_ground

        # Gravity
        self.vy += GRAVITY
        self.vy  = min(self.vy, MAX_FALL)

        # Coyote time
        if self.on_ground:
            self.coyote = 8
        elif self.coyote > 0:
            self.coyote -= 1

        # Wall slide
        if self.on_wall != 0 and not self.on_ground and self.vy > 0:
            if self.on_slime:
                self.vy = min(self.vy, SLIME_SLIDE_MAX)
            else:
                self.vy = min(self.vy, NORMAL_SLIDE_MAX)

        self.on_ground  = False
        self.on_wall    = 0
        self.on_slime   = False
        self.carry_dx   = 0
        self.carry_dy   = 0

        # Collect all solid rects (platforms + moving platforms tops)
        all_solids   = list(platforms)
        moving_rects = [mp.rect for mp in moving_platforms]
        all_solids  += moving_rects

        # Move X
        self.x += self.vx
        r = self.rect
        for idx, p in enumerate(all_solids):
            if r.colliderect(p):
                if self.vx > 0:
                    self.x = p.left - PLAYER_W
                    self.on_wall = 1
                elif self.vx < 0:
                    self.x = p.right
                    self.on_wall = -1
                self.vx = 0
                # Check slime
                if idx >= len(platforms):
                    pass  # moving platforms are not slime walls
                break

        # Check slime wall collision (X)
        r = self.rect
        for sw in slime_walls:
            if r.colliderect(sw):
                if self.vx > 0 and r.right > sw.left and r.left < sw.left:
                    self.x = sw.left - PLAYER_W
                    self.on_wall = 1
                    self.on_slime = True
                    self.vx = 0
                elif self.vx < 0 and r.left < sw.right and r.right > sw.right:
                    self.x = sw.right
                    self.on_wall = -1
                    self.on_slime = True
                    self.vx = 0

        # Also detect pressing into a slime wall while not moving (to enable climb)
        r = self.rect
        for sw in slime_walls:
            # Expanded rect for proximity
            exp = r.inflate(4, 0)
            if exp.colliderect(sw):
                if r.centerx < sw.centerx:
                    self.on_wall  = 1
                    self.on_slime = True
                else:
                    self.on_wall  = -1
                    self.on_slime = True

        # Move Y
        self.y += self.vy
        r = self.rect
        prev_x = self.x
        for idx, p in enumerate(all_solids):
            if r.colliderect(p):
                if self.vy > 0:
                    self.y       = p.top - self.h
                    self.on_ground = True
                    # Carry from moving platform
                    if idx >= len(platforms):
                        mp = moving_platforms[idx - len(platforms)]
                        self.carry_dx = mp.dx
                        self.carry_dy = mp.dy
                elif self.vy < 0:
                    self.y = p.bottom
                self.vy = 0
                break

        # Apply carry
        if self.carry_dx != 0:
            self.x += self.carry_dx

        # Land detection: was airborne, now on ground
        if self.on_ground and not self.prev_on_ground and self.prev_vy > 3:
            # Landing squash
            self.sy  = 0.55
            self.sx  = 1.45
            self.svy = 0.0
            self.svx = 0.0

        # Spring squash/stretch back to 1
        k = 0.25; d = 0.6
        ax = -k * (self.sx - 1.0)
        ay = -k * (self.sy - 1.0)
        self.svx = self.svx * d + ax
        self.svy = self.svy * d + ay
        self.sx += self.svx
        self.sy += self.svy
        self.sx = max(0.5, min(1.8, self.sx))
        self.sy = max(0.5, min(1.8, self.sy))

        # Record ghost frame
        self.ghost_frames.append(GhostFrame(
            self.x, self.y, self.sx, self.sy, self.facing, self.blob))

    def draw(self, surf):
        if self.dead:
            return
        r = self.rect
        cx = r.centerx
        cy = r.centery

        # Scaled draw
        w = int(PLAYER_W * self.sx)
        h = int(self.h   * self.sy)
        draw_x = cx - w // 2
        draw_y = cy - h // 2

        # Body
        body_rect = pygame.Rect(draw_x, draw_y, w, h)
        pygame.draw.rect(surf, GREEN, body_rect, border_radius=max(2, w//4))
        pygame.draw.rect(surf, LIME,  body_rect, 2, border_radius=max(2, w//4))

        # Eyes
        eye_y  = draw_y + max(4, h // 4)
        e_off  = max(3, w // 5)
        e_r    = max(3, w // 6)
        p_off_x = int(self.vx * 0.4)
        p_off_y = int(self.vy * 0.15)

        for sign in (-1, 1):
            ex = cx + sign * e_off
            pygame.draw.circle(surf, WHITE, (ex, eye_y), e_r)
            px = ex + self.facing * 1 + p_off_x
            py = eye_y + p_off_y
            px = max(ex - e_r + 1, min(ex + e_r - 1, px))
            py = max(eye_y - e_r + 1, min(eye_y + e_r - 1, py))
            pygame.draw.circle(surf, BLACK, (px, py), max(1, e_r // 2))

        # Mouth
        mouth_y = draw_y + h * 3 // 4
        mouth_w = w * 2 // 3
        if self.blob or abs(self.vy) > 8:
            # Wide open
            pygame.draw.arc(surf, BLACK,
                (cx - mouth_w//2, mouth_y - 4, mouth_w, 10),
                math.pi, 2*math.pi, 3)
        elif self.on_ground and self.sy < 0.75:
            # Squished, flat
            pygame.draw.line(surf, BLACK,
                (cx - mouth_w//2, mouth_y), (cx + mouth_w//2, mouth_y), 2)
        else:
            # Normal smile
            pygame.draw.arc(surf, BLACK,
                (cx - mouth_w//2, mouth_y - 3, mouth_w, 8),
                math.pi, 2*math.pi, 2)

    def draw_ghost(self, surf, frames: list):
        """Draw a faded replay ghost."""
        if not frames:
            return
        ghost_surf = pygame.Surface((PLAYER_W * 2, PLAYER_H * 2), pygame.SRCALPHA)
        # Sample every 2nd frame for performance
        for i, gf in enumerate(frames[::2]):
            w  = int(PLAYER_W * gf.sx)
            h  = int((BLOB_H if gf.blob else PLAYER_H) * gf.sy)
            cx = int(gf.x) + PLAYER_W // 2
            cy = int(gf.y) + (BLOB_H if gf.blob else PLAYER_H) // 2
            alpha = int(40 * (i / max(1, len(frames)//2)))
            r = pygame.Rect(cx - w//2, cy - h//2, w, h)
            pygame.draw.rect(surf, (60, 200, 60, alpha), r, border_radius=4)


# ── Goal (Slime Queen) ─────────────────────────────────────────────────────
class SlimeQueen:
    def __init__(self, x, y):
        self.x    = float(x)
        self.y    = float(y)
        self.anim = random.uniform(0, math.pi * 2)
        self.rect = pygame.Rect(int(x) - 14, int(y) - 28, 28, 32)

    def update(self):
        self.anim += 0.06

    def draw(self, surf):
        bob  = int(math.sin(self.anim) * 4)
        cx   = int(self.x)
        cy   = int(self.y) + bob

        # Glow ring
        for radius in [22, 18]:
            alpha = 120 if radius == 22 else 200
            pygame.draw.circle(surf, GOLD, (cx, cy), radius, 2)

        # Body (purple blob)
        pygame.draw.ellipse(surf, PURPLE,    (cx-14, cy-20, 28, 32))
        pygame.draw.ellipse(surf, LIGHT_PURPLE, (cx-12, cy-18, 24, 28), 2)

        # Eyes
        for sx in (-5, 5):
            pygame.draw.circle(surf, WHITE, (cx + sx, cy - 8), 5)
            pygame.draw.circle(surf, BLACK, (cx + sx + 1, cy - 8), 2)

        # Slime drips
        for i in range(3):
            drip_x = cx - 8 + i * 8
            drip_y = cy + 10 + int(math.sin(self.anim + i) * 3)
            pygame.draw.ellipse(surf, PURPLE, (drip_x - 3, drip_y, 6, 8))

        self.rect = pygame.Rect(cx - 14, cy - 20, 28, 32)

    def collides(self, player_rect):
        return self.rect.colliderect(player_rect)


# ── Screen Shake ───────────────────────────────────────────────────────────
class ScreenShake:
    def __init__(self):
        self.trauma = 0.0

    def add(self, amount):
        self.trauma = min(self.trauma + amount, 20.0)

    def update(self):
        if self.trauma > 0:
            self.trauma = max(0.0, self.trauma - 1.2)

    def get_offset(self):
        if self.trauma <= 0 or not SAVE.settings.shake:
            return (0, 0)
        mag = (self.trauma / 20.0) ** 2 * 12
        return (int(random.uniform(-mag, mag)), int(random.uniform(-mag, mag)))


SHAKE = ScreenShake()


# ── Ghost Replay System ────────────────────────────────────────────────────
class GhostReplays:
    def __init__(self):
        self.runs: list[list[GhostFrame]] = []  # up to 5 past runs
        self.current_run: list[GhostFrame] = []

    def record(self, frame: GhostFrame):
        self.current_run.append(frame)

    def finish_run(self):
        if self.current_run:
            self.runs.append(list(self.current_run))
            if len(self.runs) > 5:
                self.runs.pop(0)
        self.current_run = []

    def draw(self, surf):
        if not SAVE.settings.ghosts:
            return
        for run in self.runs:
            if len(run) < 2:
                continue
            # Draw every 3rd frame faded
            step = max(1, len(run) // 60)
            for i, gf in enumerate(run[::step]):
                age_ratio = i / max(1, len(run) // step)
                alpha = int(30 + 50 * age_ratio)
                w  = int(PLAYER_W * gf.sx)
                h  = int((BLOB_H if gf.blob else PLAYER_H) * gf.sy)
                cx = int(gf.x) + PLAYER_W // 2
                cy = int(gf.y) + (BLOB_H if gf.blob else PLAYER_H) // 2
                s  = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
                pygame.draw.rect(s, (60, 200, 60, alpha),
                    (0, 0, w, h), border_radius=4)
                surf.blit(s, (cx - w//2, cy - h//2))


GHOSTS = GhostReplays()


# ── Game Level Runner ──────────────────────────────────────────────────────
def grade(ms):
    s = ms / 1000
    if s < 25:  return "S"
    if s < 50:  return "A"
    if s < 100: return "B"
    if s < 200: return "C"
    return "D"


class GameLevel:
    """Runs one level. Returns 'won', 'menu', or 'quit'."""
    def __init__(self, level_index):
        self.level_index = level_index
        self.lvl = LEVELS[level_index]
        self.deaths       = 0
        self.start_ticks  = pygame.time.get_ticks()
        self.run_ticks    = 0
        self.death_timer  = 0
        self.win_timer    = 0
        self.state        = "playing"
        # particles
        self.particles: list[SlimeParticle] = []
        self.smears:    list[SlimeSmear]    = []
        # build hazards
        self._build()
        GHOSTS.current_run = []

    def _build(self):
        lvl = self.lvl
        self.platforms  = lvl["platforms"]
        self.slime_walls= lvl["slime_walls"]
        self.saws       = [Saw(s) for s in lvl["saws"]]
        self.lasers     = [Laser(l) for l in lvl["lasers"]]
        self.crushers   = [Crusher(c) for c in lvl["crushers"]]
        self.spikes     = [Spike(s) for s in lvl["spikes"]]
        self.wind_zones = [WindZone(w) for w in lvl["wind_zones"]]
        self.boost_pads = [BoostPad(b) for b in lvl["boost_pads"]]
        self.moving_plats = [MovingPlatform(m) for m in lvl["moving_platforms"]]
        self.goal       = SlimeQueen(*lvl["goal"])
        sx, sy = lvl["start"]
        self.player     = Player(sx, sy)
        self.respawn    = (sx, sy)

    def _spawn(self):
        sx, sy = self.respawn
        self.player = Player(sx, sy)

    def kill_player(self):
        if self.state != "playing":
            return
        self.deaths += 1
        SHAKE.add(12)
        self.state = "dead"
        self.death_timer = 40
        px, py = self.player.rect.center
        for _ in range(35):
            self.particles.append(SlimeParticle(px, py))
        self.player.dead = True
        GHOSTS.finish_run()

    def run(self) -> str:
        while True:
            clock.tick(FPS)
            keys = pygame.key.get_pressed()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"

            result = self.update(keys)
            if result:
                return result
            self.draw()
            pygame.display.flip()

    def update(self, keys) -> str | None:
        SHAKE.update()

        # Particles
        self.particles = [p for p in self.particles if p.life > 0]
        for p in self.particles:
            p.update()
        self.smears = [s for s in self.smears if s.life > 0]
        if len(self.smears) > 200:
            self.smears = self.smears[-200:]

        if self.state == "dead":
            self.death_timer -= 1
            if self.death_timer <= 0:
                self._spawn()
                self.state = "playing"
                self.start_ticks = pygame.time.get_ticks()
            return None

        if self.state == "won":
            self.win_timer -= 1
            if self.win_timer <= 0:
                return "won"
            return None

        if self.state != "playing":
            return None

        # Update timer
        self.run_ticks = pygame.time.get_ticks() - self.start_ticks

        # Update moving platforms
        for mp in self.moving_plats:
            mp.update()

        # Hazards
        for saw in self.saws:
            saw.update()
        for laser in self.lasers:
            laser.update()
        for crusher in self.crushers:
            crusher.update()
        for wz in self.wind_zones:
            wz.update()
        for bp in self.boost_pads:
            bp.update()

        # Player
        self.player.handle_input(keys)
        # Wind apply before physics
        for wz in self.wind_zones:
            wz.apply(self.player)
        self.player.update(self.platforms, self.slime_walls, self.moving_plats)

        # Ghost record
        r = self.player.rect
        GHOSTS.record(GhostFrame(
            self.player.x, self.player.y,
            self.player.sx, self.player.sy,
            self.player.facing, self.player.blob))

        # Slime trail
        if SAVE.settings.trail and self.player.on_ground:
            if random.random() < 0.3:
                px, py = self.player.rect.midbottom
                self.smears.append(SlimeSmear(px, py))
        if SAVE.settings.trail and self.player.on_wall != 0:
            if random.random() < 0.25:
                if self.player.on_wall == 1:
                    px = self.player.rect.right
                else:
                    px = self.player.rect.left
                py = self.player.rect.centery
                self.smears.append(SlimeSmear(px, py))

        # Landing puff
        if self.player.on_ground and not self.player.prev_on_ground:
            if self.player.prev_vy > 3:
                px, py = self.player.rect.midbottom
                for _ in range(8):
                    self.particles.append(SlimeParticle(px, py, is_puff=True))

        # Boost pad
        for bp in self.boost_pads:
            if self.player.rect.colliderect(bp.rect) and self.player.vy >= 0:
                self.player.vy    = -bp.power
                self.player.sy    = 1.5
                self.player.sx    = 0.65
                self.player.svy   = 0.0
                self.player.svx   = 0.0

        # Crusher collision
        for c in self.crushers:
            if c.collides_kill(self.player.rect):
                self.kill_player()
                return None
            # Stand on top of crusher
            top = c.top_rect()
            r   = self.player.rect
            if r.bottom >= top.top - 2 and r.bottom <= top.bottom + 4 and \
               r.right > c.rect.left and r.left < c.rect.right:
                if self.player.vy >= 0:
                    self.player.y = c.rect.top - self.player.h
                    self.player.on_ground = True
                    self.player.vy = 0

        # Death conditions
        if not self.player.dead:
            # Saws
            for saw in self.saws:
                if saw.collides(self.player.rect):
                    self.kill_player(); return None
            # Lasers
            for laser in self.lasers:
                if laser.collides(self.player.rect):
                    self.kill_player(); return None
            # Spikes
            for spike in self.spikes:
                if spike.collides(self.player.rect):
                    self.kill_player(); return None
            # OOB
            if self.player.rect.top > HEIGHT + 50:
                self.kill_player(); return None

        # Goal
        if self.goal.collides(self.player.rect):
            self.player.won = True
            self.state = "won"
            self.win_timer = 60
            final_time = self.run_ticks
            key = str(self.level_index)
            existing = SAVE.best_times.get(key, None)
            if existing is None or final_time < existing:
                SAVE.best_times[key] = final_time
            SAVE.save()
            GHOSTS.finish_run()

        self.goal.update()
        return None

    def draw(self):
        is_dark = self.lvl.get("dark", False)
        bg = DARK_BG if is_dark else BG_COL
        screen.fill(bg)

        ox, oy = SHAKE.get_offset()

        # Draw smears
        for smear in self.smears:
            smear.draw(screen)

        # Ghost replays
        GHOSTS.draw(screen)

        # Platforms
        for p in self.platforms:
            r = p.move(ox, oy)
            pygame.draw.rect(screen, GRAY, r)
            pygame.draw.rect(screen, DARK_GRAY, r, 2)

        # Slime walls
        for sw in self.slime_walls:
            r = sw.move(ox, oy)
            pygame.draw.rect(screen, SLIME_WALL_COL, r)
            # Highlight
            pygame.draw.rect(screen, LIME, r, 2)
            # Texture dots
            for dy in range(4, sw.height, 10):
                pygame.draw.circle(screen, (60, 180, 60),
                    (r.centerx, r.y + dy), 2)

        # Wind zones
        for wz in self.wind_zones:
            wz.draw(screen)

        # Boost pads
        for bp in self.boost_pads:
            bp.draw(screen)

        # Moving platforms
        for mp in self.moving_plats:
            mp.draw(screen)

        # Spikes
        for spike in self.spikes:
            spike.draw(screen)

        # Crushers
        for c in self.crushers:
            c.draw(screen)

        # Lasers
        for laser in self.lasers:
            laser.draw(screen)

        # Saws
        for saw in self.saws:
            saw.draw(screen)

        # Goal
        self.goal.draw(screen)

        # Particles
        for p in self.particles:
            p.draw(screen)

        # Player
        self.player.draw(screen)

        # HUD
        self._draw_hud()

        # Death overlay
        if self.state == "dead":
            s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, 100))
            screen.blit(s, (0, 0))
            msg = font_lg.render("YOU DIED", True, (220, 60, 60))
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - 30))

        if self.state == "won":
            msg = font_lg.render("LEVEL CLEAR!", True, GOLD)
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - 30))

    def _draw_hud(self):
        # Level name top-left
        lname = font_sm.render(
            f"{self.lvl['name']}  ({self.level_index+1}/{len(LEVELS)})",
            True, (160, 230, 160))
        screen.blit(lname, (10, 8))

        # Timer + deaths top-right
        ms   = self.run_ticks
        secs = ms // 1000
        mils = (ms % 1000) // 10
        mins = secs // 60
        secs = secs % 60
        timer_str = f"{mins:02d}:{secs:02d}.{mils:02d}"
        t_surf = font_sm.render(timer_str, True, WHITE)
        screen.blit(t_surf, (WIDTH - t_surf.get_width() - 10, 8))
        d_surf = font_sm.render(f"Deaths: {self.deaths}", True, (200, 120, 120))
        screen.blit(d_surf, (WIDTH - d_surf.get_width() - 10, 28))

        # Controls hint bottom
        hint = font_sm.render(
            "WASD/Arrows: Move  Z/Space/W/Up: Jump  S/Down: Blob  ESC: Menu",
            True, (60, 90, 60))
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 22))


# ── Level Complete Screen ──────────────────────────────────────────────────
class LevelCompleteScreen:
    def __init__(self, level_index, elapsed_ms, deaths, best_ms):
        self.level_index = level_index
        self.elapsed_ms  = elapsed_ms
        self.deaths      = deaths
        self.best_ms     = best_ms
        self.timer       = 0

    def run(self) -> str:
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_z,
                                     pygame.K_SPACE, pygame.K_n):
                        return "next"
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
            self.timer += 1
            self.draw()
            pygame.display.flip()

    def draw(self):
        screen.fill((10, 20, 10))
        y = 80
        title = font_lg.render("LEVEL COMPLETE!", True, GOLD)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, y))
        y += 80

        ms   = self.elapsed_ms
        secs = ms // 1000
        mils = (ms % 1000) // 10
        mins = secs // 60
        secs_disp = secs % 60
        time_str = f"Time: {mins:02d}:{secs_disp:02d}.{mils:02d}"
        g = grade(self.elapsed_ms)
        grade_colors = {"S": GOLD, "A": (200,220,80), "B": (100,200,200),
                        "C": (180,180,180), "D": (150,100,100)}
        gc = grade_colors.get(g, WHITE)

        lines = [
            font_med.render(time_str, True, WHITE),
            font_lg.render(f"Grade: {g}", True, gc),
            font_med.render(f"Deaths this run: {self.deaths}", True, (200,120,120)),
        ]
        if self.best_ms is not None:
            bms  = self.best_ms
            bsec = bms // 1000
            bmil = (bms % 1000) // 10
            bmin = bsec // 60
            bsec_d = bsec % 60
            lines.append(font_sm.render(
                f"Best: {bmin:02d}:{bsec_d:02d}.{bmil:02d}", True, (160,200,160)))

        for line in lines:
            screen.blit(line, (WIDTH//2 - line.get_width()//2, y))
            y += line.get_height() + 14

        y += 20
        prompt = font_med.render("ENTER / N: Next Level     ESC: Menu", True, (100,160,100))
        screen.blit(prompt, (WIDTH//2 - prompt.get_width()//2, y))


# ── Game Complete Screen ───────────────────────────────────────────────────
class GameCompleteScreen:
    def __init__(self, total_deaths, total_ms):
        self.total_deaths = total_deaths
        self.total_ms     = total_ms
        self.anim         = 0.0
        self.drips: list[DripParticle] = []

    def run(self) -> str:
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                        return "menu"
            self.anim += 0.04
            if random.random() < 0.3:
                x = random.randint(200, 600)
                self.drips.append(DripParticle(x, 100))
            self.drips = [d for d in self.drips if d.life > 0]
            for d in self.drips:
                d.update()
            self.draw()
            pygame.display.flip()

    def draw(self):
        screen.fill((10, 20, 10))
        for d in self.drips:
            d.draw(screen)

        y = 60
        title = font_xl.render("YOU WIN!", True, GOLD)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, y))
        y += 100

        ms   = self.total_ms
        secs = ms // 1000
        mils = (ms % 1000) // 10
        mins = secs // 60
        secs_d = secs % 60

        lines = [
            font_med.render(f"Total Time: {mins:02d}:{secs_d:02d}.{mils:02d}", True, WHITE),
            font_med.render(f"Total Deaths: {self.total_deaths}", True, (200,120,120)),
            font_med.render(f"Overall Grade: {grade(self.total_ms)}", True, GOLD),
            font_sm.render("", True, WHITE),
            font_med.render("A Street Corner Production", True, LIME),
            font_sm.render("", True, WHITE),
            font_sm.render("ENTER / ESC: Return to Menu", True, (80,130,80)),
        ]
        for line in lines:
            screen.blit(line, (WIDTH//2 - line.get_width()//2, y))
            y += line.get_height() + 12


# ── Settings Screen ────────────────────────────────────────────────────────
class SettingsScreen:
    def __init__(self):
        self.items = [
            ("Screen Shake",  "shake"),
            ("Ghost Replays", "ghosts"),
            ("Slime Trail",   "trail"),
            ("Back",          None),
        ]
        self.cursor = 0

    def run(self) -> str:
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.cursor = (self.cursor - 1) % len(self.items)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.cursor = (self.cursor + 1) % len(self.items)
                    elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                        label, key = self.items[self.cursor]
                        if key is None:
                            SAVE.save()
                            return "menu"
                        current = getattr(SAVE.settings, key)
                        setattr(SAVE.settings, key, not current)
                    elif event.key == pygame.K_ESCAPE:
                        SAVE.save()
                        return "menu"
            self.draw()
            pygame.display.flip()

    def draw(self):
        screen.fill(BG_COL)
        title = font_lg.render("SETTINGS", True, LIME)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 60))

        for i, (label, key) in enumerate(self.items):
            y = 180 + i * 60
            color = WHITE if i == self.cursor else (100, 160, 100)
            if key is not None:
                val  = getattr(SAVE.settings, key)
                text = f"{label}: {'ON' if val else 'OFF'}"
            else:
                text = label
            surf = font_med.render(text, True, color)
            screen.blit(surf, (WIDTH//2 - surf.get_width()//2, y))

            if i == self.cursor:
                # Slime blob cursor
                bx = WIDTH//2 - surf.get_width()//2 - 36
                by = y + surf.get_height()//2
                pygame.draw.circle(screen, GREEN, (bx, by), 10)
                pygame.draw.circle(screen, LIME,  (bx, by), 10, 2)
                pygame.draw.circle(screen, WHITE, (bx - 3, by - 3), 3)
                pygame.draw.circle(screen, BLACK, (bx - 2, by - 3), 1)

        hint = font_sm.render("WASD/Arrows: Navigate  Enter/Z: Toggle  ESC: Back",
                              True, (60, 100, 60))
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 30))


# ── Main Menu ──────────────────────────────────────────────────────────────
class MainMenu:
    def __init__(self):
        self.items  = ["PLAY", "SETTINGS", "QUIT"]
        self.cursor = 0
        self.drips: list[DripParticle] = []
        self.anim   = 0.0
        # Title letter positions (approximate for drip spawn)
        self.title_letters_x = [260, 310, 360, 400, 450, 495, 540]
        self.title_y = 80

    def run(self) -> str:
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.cursor = (self.cursor - 1) % len(self.items)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.cursor = (self.cursor + 1) % len(self.items)
                    elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                        return self.items[self.cursor].lower()
                    elif event.key == pygame.K_ESCAPE:
                        return "quit"
            self._update()
            self.draw()
            pygame.display.flip()

    def _update(self):
        self.anim += 0.05
        # Spawn drips from title
        if random.random() < 0.25:
            x = random.choice(self.title_letters_x) + random.randint(-8, 8)
            self.drips.append(DripParticle(x, self.title_y + 50))
        self.drips = [d for d in self.drips if d.life > 0]
        for d in self.drips:
            d.update()

    def draw(self):
        screen.fill(BG_COL)

        # Drips
        for d in self.drips:
            d.draw(screen)

        # Title
        title = font_xl.render("SlimBoy", True, GREEN)
        tx    = WIDTH//2 - title.get_width()//2
        screen.blit(title, (tx, self.title_y))
        # Outline
        out   = font_xl.render("SlimBoy", True, LIME)
        screen.blit(out, (tx + 1, self.title_y + 1))

        # Tagline
        tag  = font_sm.render("Slippery. Sticky. Slimy.", True, (100, 180, 100))
        screen.blit(tag, (WIDTH//2 - tag.get_width()//2, self.title_y + 80))

        # Menu items
        for i, item in enumerate(self.items):
            y     = 260 + i * 70
            color = LIME if i == self.cursor else (100, 160, 100)
            bob   = int(math.sin(self.anim * 3 + i) * 3) if i == self.cursor else 0
            surf  = font_lg.render(item, True, color)
            screen.blit(surf, (WIDTH//2 - surf.get_width()//2, y + bob))

            # Blob cursor
            if i == self.cursor:
                bx = WIDTH//2 - surf.get_width()//2 - 44
                by = y + bob + surf.get_height()//2
                pygame.draw.circle(screen, GREEN, (bx, by), 12)
                pygame.draw.circle(screen, LIME,  (bx, by), 12, 2)
                pygame.draw.circle(screen, WHITE, (bx - 4, by - 4), 4)
                pygame.draw.circle(screen, BLACK, (bx - 3, by - 4), 2)
                pygame.draw.circle(screen, WHITE, (bx + 2, by - 3), 3)
                pygame.draw.circle(screen, BLACK, (bx + 3, by - 3), 1)

        if SAVE.dark_unlocked:
            info = font_sm.render("Dark World Unlocked!", True, (180, 100, 255))
            screen.blit(info, (WIDTH//2 - info.get_width()//2, HEIGHT - 50))

        hint = font_sm.render("WASD/Arrows: Navigate  Enter/Z: Select",
                              True, (60, 100, 60))
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 28))


# ── Intro Sequence ─────────────────────────────────────────────────────────
def draw_scp_logo(surf, cx, cy, alpha):
    """Draw a film-strip SCP logo."""
    s = pygame.Surface((300, 140), pygame.SRCALPHA)
    # Film strip rectangle
    pygame.draw.rect(s, (40, 40, 40, alpha), (10, 20, 280, 100), border_radius=8)
    pygame.draw.rect(s, (200, 200, 200, alpha), (10, 20, 280, 100), 3, border_radius=8)
    # Reel holes left
    for i in range(4):
        pygame.draw.circle(s, (200, 200, 200, alpha), (30, 30 + i * 22), 6)
        pygame.draw.circle(s, (0, 0, 0, alpha),       (30, 30 + i * 22), 4)
    # Reel holes right
    for i in range(4):
        pygame.draw.circle(s, (200, 200, 200, alpha), (270, 30 + i * 22), 6)
        pygame.draw.circle(s, (0, 0, 0, alpha),        (270, 30 + i * 22), 4)
    # SCP text in strip
    scp_font = pygame.font.SysFont("monospace", 48, bold=True)
    scp_text = scp_font.render("SCP", True, (0, int(200 * alpha / 255), 0, alpha))
    s.blit(scp_text, (150 - scp_text.get_width()//2, 70 - scp_text.get_height()//2))
    surf.blit(s, (cx - 150, cy - 70))


def run_intro():
    """Run the full intro sequence. Returns when done."""
    # ── Phase 1: SCP splash ──────────────────────────────────────────────
    FADE_FRAMES = 45   # ~0.75s fade
    HOLD_FRAMES = 150  # 2.5s hold
    total = FADE_FRAMES * 2 + HOLD_FRAMES

    for frame in range(total):
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE, pygame.K_ESCAPE):
                    return  # skip

        if frame < FADE_FRAMES:
            alpha = int(255 * frame / FADE_FRAMES)
        elif frame < FADE_FRAMES + HOLD_FRAMES:
            alpha = 255
        else:
            alpha = int(255 * (1 - (frame - FADE_FRAMES - HOLD_FRAMES) / FADE_FRAMES))

        screen.fill(BLACK)
        draw_scp_logo(screen, WIDTH//2, HEIGHT//2 - 30, alpha)
        txt = font_med.render("A Street Corner Production", True,
                              (0, min(255, alpha), 0))
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 + 60))
        pygame.display.flip()

    # ── Phase 2: SlimBoy title animation ─────────────────────────────────
    drips: list[DripParticle] = []
    tagline_alpha = 0
    TITLE_HOLD = 180  # 3 seconds

    for frame in range(TITLE_HOLD + FADE_FRAMES):
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE, pygame.K_ESCAPE):
                    return  # skip

        # Spawn drips from title area
        if random.random() < 0.4:
            x = random.randint(240, 570)
            drips.append(DripParticle(x, 170))
        drips = [d for d in drips if d.life > 0]
        for d in drips:
            d.update()

        if frame > 60:
            tagline_alpha = min(255, tagline_alpha + 5)

        # Fade out last FADE_FRAMES frames
        if frame >= TITLE_HOLD:
            fade_out_alpha = int(255 * (frame - TITLE_HOLD) / FADE_FRAMES)
        else:
            fade_out_alpha = 0

        screen.fill(BLACK)

        # Title
        title = font_xl.render("SlimBoy", True, GREEN)
        tx = WIDTH//2 - title.get_width()//2
        screen.blit(title, (tx, 100))

        for d in drips:
            d.draw(screen)

        # Tagline
        if tagline_alpha > 0:
            tag_c = (0, min(255, tagline_alpha), 0)
            tag   = font_med.render("Slippery. Sticky. Slimy.", True, tag_c)
            screen.blit(tag, (WIDTH//2 - tag.get_width()//2, 210))

        # Fade-out overlay
        if fade_out_alpha > 0:
            fsurf = pygame.Surface((WIDTH, HEIGHT))
            fsurf.fill(BLACK)
            fsurf.set_alpha(fade_out_alpha)
            screen.blit(fsurf, (0, 0))

        pygame.display.flip()


# ── Main App Controller ────────────────────────────────────────────────────
class App:
    def __init__(self):
        self.total_deaths = 0
        self.total_ms     = 0

    def run(self):
        run_intro()
        while True:
            result = self._main_menu()
            if result == "quit":
                pygame.quit(); sys.exit()

    def _main_menu(self) -> str:
        menu = MainMenu()
        choice = menu.run()
        if choice == "quit":
            return "quit"
        if choice == "settings":
            ss = SettingsScreen()
            ss.run()
            return self._main_menu()
        if choice == "play":
            return self._play_game()
        return "quit"

    def _play_game(self) -> str:
        """Play all levels. Returns 'menu' or 'quit'."""
        regular_count = 3
        dark_count    = 3
        total         = regular_count + (dark_count if SAVE.dark_unlocked else 0)

        self.total_deaths = 0
        self.total_ms     = 0

        level_index = 0
        while level_index < total:
            # Run the level
            game = GameLevel(level_index)
            while True:
                clock.tick(FPS)
                keys = pygame.key.get_pressed()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return "quit"
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            return "menu"

                result = game.update(keys)
                game.draw()
                pygame.display.flip()

                if result == "quit":
                    return "quit"
                if result == "menu":
                    return "menu"
                if result == "won":
                    break

            # Level complete
            elapsed_ms = game.run_ticks
            deaths     = game.deaths
            best_ms    = SAVE.best_times.get(str(level_index))
            self.total_deaths += deaths
            self.total_ms     += elapsed_ms

            lc = LevelCompleteScreen(level_index, elapsed_ms, deaths, best_ms)
            lc_result = lc.run()
            if lc_result == "quit":
                return "quit"
            if lc_result == "menu":
                return "menu"

            # Check dark unlock after finishing level 2 (index 2)
            if level_index == regular_count - 1 and not SAVE.dark_unlocked:
                SAVE.dark_unlocked = True
                SAVE.save()
                total = regular_count + dark_count  # now include dark levels

            level_index += 1

        # Game complete
        gc = GameCompleteScreen(self.total_deaths, self.total_ms)
        gc_result = gc.run()
        if gc_result == "quit":
            return "quit"
        return "menu"


# ── Entry Point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    App().run()
