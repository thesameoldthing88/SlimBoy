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
        self.best_times: dict    = {}   # level_key ("1_1") -> ms
        self.settings            = Settings()
        self.dark_unlocked: bool = False
        self.world2_unlocked: bool = False

    def load(self):
        if not os.path.exists(SAVE_PATH):
            return
        try:
            with open(SAVE_PATH, "r") as f:
                d = json.load(f)
            self.best_times       = d.get("best_times", {})
            self.dark_unlocked    = d.get("dark_unlocked", False)
            self.world2_unlocked  = d.get("world2_unlocked", False)
            s = d.get("settings", {})
            self.settings.shake  = s.get("shake",  True)
            self.settings.ghosts = s.get("ghosts", True)
            self.settings.trail  = s.get("trail",  True)
        except Exception:
            pass

    def save(self):
        d = {
            "best_times":      self.best_times,
            "dark_unlocked":   self.dark_unlocked,
            "world2_unlocked": self.world2_unlocked,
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
# helper
def _R(*a): return pygame.Rect(*a)

LEVELS = [
    # ════════════════════════════════════════════════════
    # WORLD 1 — THE SEWERS
    # ════════════════════════════════════════════════════

    # W1-1 ── First Flush ────────────────────────────────
    {
        "name": "First Flush", "world": 1, "number": 1, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(80,490,120,16), _R(240,430,110,16), _R(390,370,110,16),
            _R(540,300,110,16), _R(660,230,120,16),
        ],
        "slime_walls":[], "boost_pads":[{"rect":_R(85,474,60,12),"power":16.0}],
        "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(320,555),"radius":18,"orbit":None},{"pos":(470,555),"radius":18,"orbit":None}],
        "lasers":[], "crushers":[], "spikes":[], "wind_zones":[],
        "orbs":[(170,460),(450,340),(680,200)],
        "goal":(720,198), "start":(40,520),
    },

    # W1-2 ── The Climb ──────────────────────────────────
    {
        "name": "The Climb", "world": 1, "number": 2, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(50,490,110,16), _R(640,490,110,16),
            _R(50,410,110,16), _R(640,410,110,16),
            _R(50,330,110,16), _R(640,330,110,16),
            _R(50,250,110,16), _R(640,250,110,16),
            _R(50,170,110,16), _R(640,170,110,16),
            _R(300,100,200,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[
            {"pos":(160,480),"radius":16,"orbit":None},
            {"pos":(750,480),"radius":16,"orbit":None},
            {"pos":(160,320),"radius":16,"orbit":None},
            {"pos":(750,400),"radius":16,"orbit":None},
        ],
        "lasers":[{"p1":(160,250),"p2":(640,250),"on_time":60,"off_time":60}],
        "crushers":[], "spikes":[], "wind_zones":[],
        "orbs":[(640,220),(50,220),(400,70)],
        "goal":(400,68), "start":(40,520),
    },

    # W1-3 ── Sticky Business ────────────────────────────
    {
        "name": "Sticky Business", "world": 1, "number": 3, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(60,480,120,16), _R(100,320,100,16),
            _R(580,480,120,16), _R(600,320,100,16),
            _R(280,160,240,16),
        ],
        "slime_walls":[_R(196,300,16,220), _R(596,300,16,220)],
        "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(350,540),"radius":20,"orbit":None},{"pos":(420,400),"radius":18,"orbit":None}],
        "lasers":[], "crushers":[],
        "spikes":[{"rect":_R(280,146,240,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(100,290),(600,290),(400,130)],
        "goal":(400,128), "start":(40,520),
    },

    # W1-4 ── Spinning Danger ────────────────────────────
    {
        "name": "Spinning Danger", "world": 1, "number": 4, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(60,500,160,16), _R(580,500,160,16),
            _R(200,400,100,16), _R(500,400,100,16),
            _R(320,300,160,16), _R(300,180,200,16),
        ],
        "slime_walls":[], "boost_pads":[{"rect":_R(60,484,80,12),"power":15.0}],
        "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[
            {"pos":(250,540),"radius":20,"orbit":None},
            {"pos":(430,540),"radius":20,"orbit":None},
            {"pos":(570,540),"radius":18,"orbit":None},
            {"pos":(300,460),"radius":18,"orbit":None},
            {"pos":(490,390),"radius":16,"orbit":{"cx":490,"cy":390,"r":55,"speed":0.04}},
        ],
        "lasers":[], "crushers":[], "spikes":[], "wind_zones":[],
        "orbs":[(200,370),(500,370),(395,150)],
        "goal":(395,148), "start":(40,520),
    },

    # W1-5 ── The Conveyor ───────────────────────────────
    {
        "name": "The Conveyor", "world": 1, "number": 5, "dark": False,
        "platforms": [
            _R(0,568,150,32), _R(650,568,150,32),
            _R(0,0,16,600), _R(784,0,16,600),
            _R(650,440,130,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(150,510,90,14),"waypoints":[(150,510),(340,510)],"speed":2.5},
            {"rect":_R(380,480,90,14),"waypoints":[(380,460),(380,520)],"speed":2.0},
            {"rect":_R(490,510,90,14),"waypoints":[(490,510),(640,510)],"speed":3.0},
        ],
        "acid_pools":[_R(150,542,500,26)], "moving_spikes":[],
        "saws":[{"pos":(400,460),"radius":18,"orbit":None}],
        "lasers":[], "crushers":[],
        "spikes":[{"rect":_R(650,426,130,14),"dir":"up"}],
        "wind_zones":[],
        "orbs":[(200,495),(450,465),(700,400)],
        "goal":(715,530), "start":(40,520),
    },

    # W1-6 ── Laser Tag ──────────────────────────────────
    {
        "name": "Laser Tag", "world": 1, "number": 6, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(80,460,120,16), _R(280,360,110,16), _R(460,460,110,16),
            _R(600,300,160,16), _R(280,160,200,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(370,350),"radius":18,"orbit":None}],
        "lasers":[
            {"p1":(16,510),"p2":(350,510),"on_time":70,"off_time":55},
            {"p1":(390,410),"p2":(390,200),"on_time":55,"off_time":70},
            {"p1":(480,300),"p2":(770,300),"on_time":65,"off_time":50},
        ],
        "crushers":[], "spikes":[{"rect":_R(600,286,160,14),"dir":"down"}], "wind_zones":[],
        "orbs":[(100,430),(460,430),(300,130)],
        "goal":(380,128), "start":(40,520),
    },

    # W1-7 ── Press F ────────────────────────────────────
    {
        "name": "Press F", "world": 1, "number": 7, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(60,500,100,16), _R(220,430,100,16),
            _R(380,360,100,16), _R(540,290,100,16), _R(660,220,120,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(340,540),"radius":18,"orbit":None},{"pos":(500,540),"radius":18,"orbit":None}],
        "lasers":[],
        "crushers":[
            {"rect":_R(180,30,80,28),"travel":380,"period":180},
            {"rect":_R(360,30,80,28),"travel":330,"period":220},
            {"rect":_R(540,30,80,28),"travel":280,"period":160},
        ],
        "spikes":[], "wind_zones":[],
        "orbs":[(120,470),(380,330),(680,190)],
        "goal":(700,188), "start":(40,520),
    },

    # W1-8 ── Blown Away ─────────────────────────────────
    {
        "name": "Blown Away", "world": 1, "number": 8, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(50,460,100,16), _R(200,370,90,16), _R(390,290,90,16),
            _R(560,370,90,16), _R(660,200,120,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(390,540),"radius":20,"orbit":None}],
        "lasers":[], "crushers":[],
        "spikes":[{"rect":_R(350,554,100,14),"dir":"up"}],
        "wind_zones":[
            {"rect":_R(160,80,200,420),"force":(2.8,0.0)},
            {"rect":_R(450,80,200,420),"force":(-2.8,0.0)},
        ],
        "orbs":[(200,340),(560,340),(680,170)],
        "goal":(700,168), "start":(40,520),
    },

    # W1-9 ── Squeeze ────────────────────────────────────
    {
        "name": "Squeeze", "world": 1, "number": 9, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(50,520,100,16),
            # Squeeze passage 1: 18px gap at y=450-468
            _R(180,468,180,16), _R(180,450,180,16),
            # Open area
            _R(400,400,80,16),
            # Squeeze passage 2: 18px gap at y=340-358
            _R(500,358,180,16), _R(500,340,180,16),
            # Final platforms
            _R(360,260,120,16), _R(200,180,160,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(300,540),"radius":16,"orbit":None},{"pos":(600,430),"radius":16,"orbit":None}],
        "lasers":[], "crushers":[],
        "spikes":[{"rect":_R(360,246,120,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(270,440),(580,330),(240,150)],
        "goal":(250,148), "start":(40,520),
    },

    # W1-10 ── The Gauntlet ──────────────────────────────
    {
        "name": "The Gauntlet", "world": 1, "number": 10, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(60,490,90,16), _R(200,430,80,16), _R(330,360,80,16),
            _R(480,430,80,16), _R(610,360,80,16),
            _R(500,260,100,16), _R(280,180,100,16), _R(550,110,120,16),
        ],
        "slime_walls":[_R(196,180,16,200)],
        "boost_pads":[{"rect":_R(60,474,60,12),"power":14.0}],
        "moving_platforms":[
            {"rect":_R(360,500,80,14),"waypoints":[(360,500),(480,500)],"speed":2.5},
            {"rect":_R(150,280,80,14),"waypoints":[(150,280),(300,280)],"speed":2.0},
        ],
        "acid_pools":[_R(310,542,180,26)],
        "moving_spikes":[],
        "saws":[
            {"pos":(250,420),"radius":18,"orbit":None},
            {"pos":(550,540),"radius":18,"orbit":None},
            {"pos":(590,350),"radius":16,"orbit":None},
            {"pos":(430,280),"radius":16,"orbit":{"cx":430,"cy":280,"r":60,"speed":0.045}},
        ],
        "lasers":[
            {"p1":(330,360),"p2":(460,360),"on_time":55,"off_time":50},
            {"p1":(500,260),"p2":(400,260),"on_time":60,"off_time":45},
        ],
        "crushers":[{"rect":_R(540,20,100,26),"travel":80,"period":140}],
        "spikes":[{"rect":_R(280,166,100,14),"dir":"down"}],
        "wind_zones":[{"rect":_R(600,100,170,250),"force":(-1.5,0.0)}],
        "orbs":[(200,400),(510,230),(570,80)],
        "goal":(610,78), "start":(40,520),
    },

    # W1-11 ── Speed Run ─────────────────────────────────
    {
        "name": "Speed Run", "world": 1, "number": 11, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(80,500,80,16), _R(200,450,60,16), _R(300,400,60,16),
            _R(400,350,60,16), _R(500,300,60,16), _R(600,250,60,16),
            _R(660,180,100,16), _R(450,180,100,16), _R(240,180,100,16),
            _R(100,180,100,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[
            {"pos":(160,490),"radius":16,"orbit":None},
            {"pos":(340,390),"radius":16,"orbit":None},
            {"pos":(540,290),"radius":16,"orbit":None},
            {"pos":(680,170),"radius":16,"orbit":None},
        ],
        "lasers":[
            {"p1":(200,450),"p2":(296,450),"on_time":40,"off_time":40},
            {"p1":(400,350),"p2":(496,350),"on_time":35,"off_time":45},
        ],
        "crushers":[], "spikes":[{"rect":_R(450,166,100,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(300,370),(600,220),(100,150)],
        "goal":(150,148), "start":(40,520),
    },

    # W1-12 ── KING SLIME (Boss) ─────────────────────────
    {
        "name": "KING SLIME", "world": 1, "number": 12, "dark": False,
        "platforms": [
            _R(0,568,180,32), _R(310,568,180,32), _R(620,568,180,32),
            _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(80,360,100,16), _R(340,300,120,16), _R(600,360,100,16),
            _R(310,150,180,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(180,500,80,14),"waypoints":[(180,500),(310,500)],"speed":3.0},
            {"rect":_R(500,500,80,14),"waypoints":[(500,500),(620,500)],"speed":3.0},
        ],
        "acid_pools":[_R(180,542,130,26), _R(500,542,120,26)],
        "moving_spikes":[],
        "saws":[
            {"pos":(400,300),"radius":32,"orbit":{"cx":400,"cy":300,"r":175,"speed":0.022}},
            {"pos":(400,300),"radius":20,"orbit":{"cx":400,"cy":300,"r":95,"speed":-0.042}},
            {"pos":(400,300),"radius":18,"orbit":{"cx":400,"cy":300,"r":135,"speed":0.058}},
        ],
        "lasers":[
            {"p1":(16,360),"p2":(200,360),"on_time":50,"off_time":50},
            {"p1":(600,360),"p2":(784,360),"on_time":50,"off_time":50},
        ],
        "crushers":[], "spikes":[{"rect":_R(310,136,180,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(80,330),(340,270),(700,330)],
        "goal":(400,118), "start":(40,520),
    },

    # ════════════════════════════════════════════════════
    # WORLD 2 — THE FACTORY
    # ════════════════════════════════════════════════════

    # W2-1 ── Assembly Line ──────────────────────────────
    {
        "name": "Assembly Line", "world": 2, "number": 1, "dark": False,
        "platforms": [
            _R(0,568,120,32), _R(680,568,120,32),
            _R(0,0,16,600), _R(784,0,16,600),
            _R(630,440,150,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(120,510,95,14),"waypoints":[(120,510),(280,510)],"speed":2.8},
            {"rect":_R(300,480,95,14),"waypoints":[(300,460),(300,520)],"speed":2.2},
            {"rect":_R(420,510,95,14),"waypoints":[(420,510),(580,510)],"speed":3.2},
            {"rect":_R(190,390,85,14),"waypoints":[(190,390),(400,390)],"speed":2.5},
            {"rect":_R(450,320,85,14),"waypoints":[(450,320),(640,320)],"speed":2.0},
        ],
        "acid_pools":[_R(120,542,560,26)], "moving_spikes":[],
        "saws":[
            {"pos":(280,480),"radius":18,"orbit":None},
            {"pos":(500,450),"radius":18,"orbit":None},
        ],
        "lasers":[], "crushers":[],
        "spikes":[{"rect":_R(630,426,150,14),"dir":"up"}],
        "wind_zones":[],
        "orbs":[(340,460),(500,360),(640,290)],
        "goal":(700,530), "start":(40,520),
    },

    # W2-2 ── Spike Protocol ─────────────────────────────
    {
        "name": "Spike Protocol", "world": 2, "number": 2, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(80,490,120,16), _R(250,420,120,16), _R(430,350,120,16),
            _R(600,280,120,16), _R(400,190,160,16), _R(180,140,140,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[],
        "moving_spikes":[
            {"rect":_R(80,476,30,14),"path":[(80,476),(170,476)],"speed":1.8,"dir":"up"},
            {"rect":_R(250,406,30,14),"path":[(250,406),(340,406)],"speed":2.0,"dir":"up"},
            {"rect":_R(430,336,30,14),"path":[(430,336),(520,336)],"speed":2.2,"dir":"up"},
            {"rect":_R(600,266,30,14),"path":[(600,266),(690,266)],"speed":1.5,"dir":"up"},
        ],
        "saws":[{"pos":(390,450),"radius":18,"orbit":None},{"pos":(570,450),"radius":16,"orbit":None}],
        "lasers":[], "crushers":[],
        "spikes":[{"rect":_R(400,176,160,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(150,460),(480,320),(250,110)],
        "goal":(250,108), "start":(40,520),
    },

    # W2-3 ── Toxic Vats ─────────────────────────────────
    {
        "name": "Toxic Vats", "world": 2, "number": 3, "dark": False,
        "platforms": [
            _R(0,568,100,32), _R(700,568,100,32),
            _R(0,0,16,600), _R(784,0,16,600),
            _R(300,480,80,16), _R(500,430,80,16),
            _R(150,360,80,16), _R(400,300,80,16), _R(620,250,120,16),
            _R(350,160,160,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(100,510,80,14),"waypoints":[(100,510),(290,510)],"speed":2.5},
            {"rect":_R(390,510,80,14),"waypoints":[(390,490),(600,490)],"speed":2.8},
            {"rect":_R(600,510,80,14),"waypoints":[(600,510),(700,510)],"speed":2.0},
        ],
        "acid_pools":[
            _R(100,542,200,26), _R(380,542,130,26), _R(590,542,110,26),
        ],
        "moving_spikes":[],
        "saws":[
            {"pos":(300,460),"radius":18,"orbit":None},
            {"pos":(500,410),"radius":18,"orbit":None},
            {"pos":(450,280),"radius":16,"orbit":{"cx":450,"cy":280,"r":60,"speed":0.04}},
        ],
        "lasers":[{"p1":(150,360),"p2":(390,360),"on_time":65,"off_time":55}],
        "crushers":[], "spikes":[], "wind_zones":[],
        "orbs":[(250,450),(430,270),(400,130)],
        "goal":(420,128), "start":(40,520),
    },

    # W2-4 ── The Dash ───────────────────────────────────
    {
        "name": "The Dash", "world": 2, "number": 4, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(60,490,160,16),
            # Gap too wide to jump: 240px. Dash required.
            _R(380,490,160,16),
            _R(600,490,160,16),
            _R(60,380,100,16), _R(700,380,80,16),
            _R(300,280,160,16), _R(500,200,160,16),
            # Secret dash alcove
            _R(660,100,120,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[],
        "acid_pools":[_R(220,542,160,26)],  # acid in the big gap
        "moving_spikes":[],
        "saws":[{"pos":(380,555),"radius":16,"orbit":None},{"pos":(560,555),"radius":16,"orbit":None}],
        "lasers":[{"p1":(300,280),"p2":(460,280),"on_time":50,"off_time":60}],
        "crushers":[{"rect":_R(460,20,100,26),"travel":350,"period":200}],
        "spikes":[], "wind_zones":[],
        "orbs":[(430,460),(350,250),(700,70)],
        "goal":(550,168), "start":(40,520),
    },

    # W2-5 ── Piston Alley ───────────────────────────────
    {
        "name": "Piston Alley", "world": 2, "number": 5, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(60,500,90,16), _R(700,500,90,16),
            _R(200,420,80,16), _R(400,350,80,16), _R(580,420,80,16),
            _R(300,230,160,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(180,500,80,14),"waypoints":[(180,500),(370,500)],"speed":3.0},
        ],
        "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(400,440),"radius":18,"orbit":None}],
        "lasers":[],
        "crushers":[
            {"rect":_R(100,20,80,28),"travel":450,"period":160},
            {"rect":_R(230,20,80,28),"travel":400,"period":200},
            {"rect":_R(360,20,80,28),"travel":350,"period":140},
            {"rect":_R(490,20,80,28),"travel":400,"period":180},
            {"rect":_R(620,20,80,28),"travel":450,"period":220},
        ],
        "spikes":[], "wind_zones":[],
        "orbs":[(200,390),(580,390),(380,200)],
        "goal":(380,198), "start":(40,520),
    },

    # W2-6 ── Laser Matrix ───────────────────────────────
    {
        "name": "Laser Matrix", "world": 2, "number": 6, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(60,490,100,16), _R(220,410,80,16), _R(380,330,80,16),
            _R(540,410,80,16), _R(680,490,100,16),
            _R(300,200,200,16),
        ],
        "slime_walls":[], "boost_pads":[], "moving_platforms":[], "acid_pools":[], "moving_spikes":[],
        "saws":[{"pos":(390,540),"radius":20,"orbit":None}],
        "lasers":[
            {"p1":(16,440),"p2":(400,440),"on_time":50,"off_time":60},
            {"p1":(400,440),"p2":(784,440),"on_time":50,"off_time":60},
            {"p1":(220,350),"p2":(450,350),"on_time":45,"off_time":65},
            {"p1":(350,250),"p2":(600,250),"on_time":55,"off_time":50},
            {"p1":(16,300),"p2":(300,300),"on_time":60,"off_time":45},
        ],
        "crushers":[],
        "spikes":[{"rect":_R(300,186,200,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(100,460),(680,460),(400,170)],
        "goal":(400,168), "start":(40,520),
    },

    # W2-7 ── Turbine ────────────────────────────────────
    {
        "name": "Turbine", "world": 2, "number": 7, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(60,500,120,16), _R(620,500,120,16),
            _R(60,380,100,16), _R(620,380,100,16),
            _R(60,240,100,16), _R(620,240,100,16),
            _R(300,130,200,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(200,520,80,14),"waypoints":[(200,520),(580,520)],"speed":3.0},
            {"rect":_R(200,400,80,14),"waypoints":[(200,400),(580,400)],"speed":2.5},
            {"rect":_R(200,260,80,14),"waypoints":[(200,260),(580,260)],"speed":2.0},
        ],
        "acid_pools":[], "moving_spikes":[],
        "saws":[
            {"pos":(400,540),"radius":18,"orbit":None},
            {"pos":(400,400),"radius":16,"orbit":None},
        ],
        "lasers":[{"p1":(160,240),"p2":(620,240),"on_time":55,"off_time":55}],
        "crushers":[],
        "spikes":[{"rect":_R(300,116,200,14),"dir":"down"}],
        "wind_zones":[
            {"rect":_R(200,80,400,430),"force":(0.0,-1.8)},
        ],
        "orbs":[(60,350),(620,350),(390,100)],
        "goal":(400,98), "start":(40,520),
    },

    # W2-8 ── Acid Rising ────────────────────────────────
    {
        "name": "Acid Rising", "world": 2, "number": 8, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600),
            _R(60,500,80,16), _R(200,460,60,16), _R(310,510,60,16),
            _R(420,460,60,16), _R(530,510,60,16), _R(640,460,80,16),
            _R(200,370,80,16), _R(430,330,80,16), _R(620,290,100,16),
            # Squeeze
            _R(100,230,180,16), _R(100,212,180,16),
            _R(350,160,160,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(290,490,80,14),"waypoints":[(290,490),(530,490)],"speed":2.0},
        ],
        "acid_pools":[
            _R(140,542,80,26), _R(370,542,80,26), _R(600,542,80,26),
        ],
        "moving_spikes":[
            {"rect":_R(200,356,30,14),"path":[(200,356),(260,356)],"speed":1.5,"dir":"up"},
            {"rect":_R(430,316,30,14),"path":[(430,316),(500,316)],"speed":1.8,"dir":"up"},
        ],
        "saws":[
            {"pos":(300,420),"radius":18,"orbit":{"cx":300,"cy":420,"r":70,"speed":0.04}},
            {"pos":(550,350),"radius":16,"orbit":{"cx":550,"cy":350,"r":55,"speed":-0.05}},
        ],
        "lasers":[{"p1":(100,230),"p2":(100,212),"on_time":1,"off_time":1}],  # decoration
        "crushers":[], "spikes":[], "wind_zones":[],
        "orbs":[(640,430),(350,130),(200,180)],
        "goal":(430,128), "start":(40,520),
    },

    # W2-9 ── The Deep Vat ───────────────────────────────
    {
        "name": "The Deep Vat", "world": 2, "number": 9, "dark": False,
        "platforms": [
            _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            # Bottom zone
            _R(60,540,200,28), _R(540,540,200,28),
            # Mid zone
            _R(100,420,100,16), _R(350,390,100,16), _R(600,420,100,16),
            _R(200,310,80,16), _R(450,280,80,16),
            # Slime climb zone entry
            _R(60,200,100,16), _R(620,200,100,16),
            # Top zone
            _R(300,100,200,16),
        ],
        "slime_walls":[_R(196,100,16,250), _R(596,100,16,250)],
        "boost_pads":[{"rect":_R(60,524,80,14),"power":16.0}],
        "moving_platforms":[
            {"rect":_R(300,490,80,14),"waypoints":[(300,490),(530,490)],"speed":2.5},
            {"rect":_R(200,340,80,14),"waypoints":[(200,340),(400,340)],"speed":2.0},
        ],
        "acid_pools":[_R(260,555,280,13)],
        "moving_spikes":[
            {"rect":_R(100,406,30,14),"path":[(100,406),(180,406)],"speed":1.5,"dir":"up"},
        ],
        "saws":[
            {"pos":(400,430),"radius":18,"orbit":{"cx":400,"cy":430,"r":80,"speed":0.035}},
            {"pos":(350,290),"radius":16,"orbit":None},
        ],
        "lasers":[
            {"p1":(200,310),"p2":(450,310),"on_time":55,"off_time":55},
            {"p1":(60,200),"p2":(200,200),"on_time":60,"off_time":50},
        ],
        "crushers":[
            {"rect":_R(310,20,180,26),"travel":70,"period":150},
        ],
        "spikes":[{"rect":_R(300,86,200,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(540,390),(450,250),(400,70)],
        "goal":(400,68), "start":(300,500),
    },

    # W2-10 ── Final Assembly ────────────────────────────
    {
        "name": "Final Assembly", "world": 2, "number": 10, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(60,500,80,16), _R(180,450,70,16), _R(290,500,70,16),
            _R(400,430,70,16), _R(510,500,70,16), _R(620,440,80,16),
            _R(200,340,80,16), _R(380,280,80,16), _R(560,220,80,16),
            _R(700,160,80,16), _R(400,100,200,16),
        ],
        "slime_walls":[_R(396,100,16,180)],
        "boost_pads":[{"rect":_R(60,484,60,12),"power":13.0}],
        "moving_platforms":[
            {"rect":_R(160,480,70,14),"waypoints":[(160,480),(400,480)],"speed":2.8},
            {"rect":_R(490,380,70,14),"waypoints":[(490,360),(490,430)],"speed":2.2},
        ],
        "acid_pools":[_R(290,542,220,26)],
        "moving_spikes":[
            {"rect":_R(200,326,30,14),"path":[(200,326),(260,326)],"speed":2.0,"dir":"up"},
            {"rect":_R(560,206,30,14),"path":[(560,206),(620,206)],"speed":2.2,"dir":"up"},
        ],
        "saws":[
            {"pos":(320,460),"radius":18,"orbit":None},
            {"pos":(550,480),"radius":16,"orbit":None},
            {"pos":(390,290),"radius":18,"orbit":{"cx":390,"cy":290,"r":65,"speed":0.042}},
            {"pos":(680,150),"radius":16,"orbit":None},
        ],
        "lasers":[
            {"p1":(200,340),"p2":(370,340),"on_time":50,"off_time":50},
            {"p1":(560,220),"p2":(700,220),"on_time":55,"off_time":45},
            {"p1":(400,100),"p2":(600,100),"on_time":60,"off_time":40},
        ],
        "crushers":[
            {"rect":_R(500,20,80,26),"travel":130,"period":140},
        ],
        "spikes":[{"rect":_R(400,86,200,14),"dir":"down"}],
        "wind_zones":[{"rect":_R(600,100,170,280),"force":(-1.8,0.0)}],
        "orbs":[(380,250),(680,130),(400,70)],
        "goal":(500,68), "start":(40,520),
    },

    # W2-11 ── Speed Factory ─────────────────────────────
    {
        "name": "Speed Factory", "world": 2, "number": 11, "dark": False,
        "platforms": [
            _R(0,568,800,32), _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(60,500,70,16), _R(170,460,60,16), _R(270,500,60,16),
            _R(370,440,60,16), _R(470,500,60,16), _R(570,440,60,16),
            _R(670,480,110,16),
            _R(100,370,80,16), _R(280,300,80,16), _R(460,230,80,16),
            _R(620,160,140,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(130,500,70,14),"waypoints":[(130,500),(250,500)],"speed":3.5},
            {"rect":_R(430,500,70,14),"waypoints":[(430,500),(560,500)],"speed":4.0},
        ],
        "acid_pools":[_R(240,542,100,26), _R(540,542,80,26)],
        "moving_spikes":[
            {"rect":_R(100,356,30,14),"path":[(100,356),(160,356)],"speed":2.5,"dir":"up"},
            {"rect":_R(280,286,30,14),"path":[(280,286),(340,286)],"speed":2.8,"dir":"up"},
            {"rect":_R(460,216,30,14),"path":[(460,216),(520,216)],"speed":3.0,"dir":"up"},
        ],
        "saws":[
            {"pos":(300,490),"radius":16,"orbit":None},
            {"pos":(540,490),"radius":16,"orbit":None},
            {"pos":(400,380),"radius":16,"orbit":None},
            {"pos":(570,310),"radius":14,"orbit":None},
        ],
        "lasers":[
            {"p1":(170,460),"p2":(260,460),"on_time":30,"off_time":35},
            {"p1":(370,440),"p2":(460,440),"on_time":28,"off_time":38},
            {"p1":(100,370),"p2":(270,370),"on_time":35,"off_time":30},
        ],
        "crushers":[],
        "spikes":[{"rect":_R(620,146,140,14),"dir":"down"}],
        "wind_zones":[],
        "orbs":[(370,410),(460,200),(680,130)],
        "goal":(690,128), "start":(40,520),
    },

    # W2-12 ── THE OVERSEER (Boss) ───────────────────────
    {
        "name": "THE OVERSEER", "world": 2, "number": 12, "dark": False,
        "platforms": [
            _R(0,0,16,600), _R(784,0,16,600), _R(0,0,800,16),
            _R(200,568,100,32), _R(500,568,100,32),
            _R(100,420,100,16), _R(600,420,100,16),
            _R(280,280,80,16), _R(440,280,80,16),
            _R(310,100,180,16),
        ],
        "slime_walls":[], "boost_pads":[],
        "moving_platforms":[
            {"rect":_R(16,520,180,14),"waypoints":[(16,520),(200,520)],"speed":3.5},
            {"rect":_R(600,520,180,14),"waypoints":[(600,520),(770,520)],"speed":3.5},
        ],
        "acid_pools":[
            _R(16,542,184,26), _R(300,542,200,26), _R(600,542,184,26),
        ],
        "moving_spikes":[
            {"rect":_R(100,406,30,14),"path":[(100,406),(180,406)],"speed":2.5,"dir":"up"},
            {"rect":_R(600,406,30,14),"path":[(600,406),(680,406)],"speed":2.5,"dir":"up"},
        ],
        "saws":[
            {"pos":(400,300),"radius":28,"orbit":{"cx":400,"cy":300,"r":170,"speed":0.025}},
            {"pos":(400,300),"radius":18,"orbit":{"cx":400,"cy":300,"r":90,"speed":-0.044}},
            {"pos":(400,300),"radius":16,"orbit":{"cx":400,"cy":300,"r":130,"speed":0.060}},
        ],
        "lasers":[
            {"p1":(16,280),"p2":(300,280),"on_time":45,"off_time":45},
            {"p1":(500,280),"p2":(784,280),"on_time":45,"off_time":45},
            {"p1":(100,420),"p2":(600,420),"on_time":60,"off_time":40},
            {"p1":(280,280),"p2":(520,280),"on_time":40,"off_time":55},
        ],
        "crushers":[
            {"rect":_R(60,20,130,30),"travel":380,"period":280},
            {"rect":_R(335,20,130,30),"travel":380,"period":280},
            {"rect":_R(610,20,130,30),"travel":380,"period":280},
        ],
        "spikes":[
            {"rect":_R(310,86,180,14),"dir":"down"},
            {"rect":_R(16,554,184,14),"dir":"up"},
            {"rect":_R(600,554,184,14),"dir":"up"},
        ],
        "wind_zones":[],
        "orbs":[(100,390),(600,390),(400,70)],
        "goal":(400,68), "start":(300,530),
    },
]

# World indices: W1 = LEVELS[0:12], W2 = LEVELS[12:24]
WORLD_LEVELS = {1: LEVELS[0:12], 2: LEVELS[12:24]}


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
        # Slime dash
        self.dash_available  = True
        self.dash_cooldown   = 0
        self.dashing         = False
        self.dash_timer      = 0
        self.dash_dir        = 1
        self.last_tap_dir    = 0
        self.last_tap_time   = 0
        self.dash_trail: list[tuple] = []   # (x, y, alpha)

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

        # Slime dash: double-tap detection
        now = pygame.time.get_ticks()
        tap_dir = 1 if right and not left else (-1 if left and not right else 0)
        if tap_dir != 0:
            # Only on new key-press events we detect double tap via timing
            pass
        # Dash cooldown
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
        # Dash active
        if self.dashing:
            self.dash_timer -= 1
            self.vx = self.dash_dir * 16
            self.dash_trail.append((self.x, self.y, 180))
            if self.dash_timer <= 0:
                self.dashing = False
        # Trim trail
        self.dash_trail = [(x, y, max(0, a - 30)) for x, y, a in self.dash_trail if a > 0]

    def trigger_dash(self, direction: int):
        """Called on double-tap. direction: -1 or 1."""
        if self.dash_available and self.dash_cooldown == 0 and not self.dashing:
            self.dashing       = True
            self.dash_timer    = 8
            self.dash_dir      = direction
            self.dash_available = False
            self.dash_cooldown  = 25
            self.sx = 0.6; self.sy = 1.3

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

        # Reset dash on land or wall contact
        if self.on_ground or self.on_wall != 0:
            self.dash_available = True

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
        # Dash trail afterimages
        for tx, ty, ta in self.dash_trail:
            s = pygame.Surface((PLAYER_W, PLAYER_H), pygame.SRCALPHA)
            pygame.draw.rect(s, (60, 220, 60, ta), (0, 0, PLAYER_W, PLAYER_H), border_radius=4)
            surf.blit(s, (int(tx), int(ty)))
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


# ── New Hazard Classes ─────────────────────────────────────────────────────
class AcidPool:
    def __init__(self, rect):
        self.rect  = rect
        self.anim  = random.uniform(0, math.pi * 2)
        self.bubbles: list[dict] = []

    def update(self):
        self.anim += 0.04
        if random.random() < 0.18:
            bx = random.randint(self.rect.left + 4, self.rect.right - 4)
            self.bubbles.append({"x": bx, "y": float(self.rect.top), "vy": -random.uniform(0.5, 1.5), "r": random.randint(2, 5), "life": random.randint(20, 50)})
        self.bubbles = [b for b in self.bubbles if b["life"] > 0]
        for b in self.bubbles:
            b["y"] += b["vy"]
            b["life"] -= 1

    def draw(self, surf):
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        s.fill((40, 220, 40, 160))
        surf.blit(s, (self.rect.topleft))
        # Animated surface shimmer
        shimmer_y = self.rect.top + int(math.sin(self.anim * 2) * 2)
        pygame.draw.line(surf, (120, 255, 80), (self.rect.left, shimmer_y), (self.rect.right, shimmer_y), 2)
        for b in self.bubbles:
            pygame.draw.circle(surf, (80, 255, 80), (int(b["x"]), int(b["y"])), b["r"], 1)

    def collides(self, rect):
        return self.rect.colliderect(rect)


class MovingSpike:
    def __init__(self, data):
        self.rect    = data["rect"].copy()
        self.path    = list(data["path"])
        self.speed   = data["speed"]
        self.dir     = data["dir"]
        self.idx     = 0
        self._compute_dir()

    def _compute_dir(self):
        nxt = self.path[(self.idx + 1) % len(self.path)]
        dx  = nxt[0] - self.rect.x
        dy  = nxt[1] - self.rect.y
        dist = math.hypot(dx, dy) or 1
        self.mvx = dx / dist * self.speed
        self.mvy = dy / dist * self.speed

    def update(self):
        self.rect.x += int(self.mvx)
        self.rect.y += int(self.mvy)
        nxt = self.path[(self.idx + 1) % len(self.path)]
        if abs(self.rect.x - nxt[0]) < self.speed + 1 and abs(self.rect.y - nxt[1]) < self.speed + 1:
            self.rect.x = nxt[0]; self.rect.y = nxt[1]
            self.idx = (self.idx + 1) % len(self.path)
            self._compute_dir()

    def draw(self, surf):
        r = self.rect
        n = max(1, r.width // 10) if self.dir in ("up","down") else max(1, r.height // 10)
        w = (r.width // n) if self.dir in ("up","down") else (r.height // n)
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
            else:
                by = r.y + i * w
                pts = [(r.left, by), (r.right, by + w//2), (r.left, by + w)]
            pygame.draw.polygon(surf, SPIKE_COL, pts)

    def collides(self, rect):
        return self.rect.colliderect(rect)


class SlimeOrb:
    def __init__(self, x, y):
        self.x       = float(x)
        self.y       = float(y)
        self.anim    = random.uniform(0, math.pi * 2)
        self.collected = False
        self.rect    = pygame.Rect(int(x) - 8, int(y) - 8, 16, 16)
        self.burst: list[SlimeParticle] = []

    def update(self):
        self.anim += 0.07
        self.burst = [p for p in self.burst if p.life > 0]
        for p in self.burst:
            p.update()

    def collect(self):
        if not self.collected:
            self.collected = True
            for _ in range(12):
                self.burst.append(SlimeParticle(self.x, self.y))

    def draw(self, surf):
        for p in self.burst:
            p.draw(surf)
        if self.collected:
            return
        bob = math.sin(self.anim) * 3
        cx, cy = int(self.x), int(self.y + bob)
        glow_r = 14 + int(math.sin(self.anim * 2) * 2)
        pygame.draw.circle(surf, (20, 100, 20), (cx, cy), glow_r, 2)
        pygame.draw.circle(surf, LIME, (cx, cy), 8)
        pygame.draw.circle(surf, WHITE, (cx - 3, cy - 3), 3)
        self.rect = pygame.Rect(cx - 8, cy - 8, 16, 16)

    def collides(self, rect):
        return not self.collected and self.rect.colliderect(rect)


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
        self.platforms    = lvl["platforms"]
        self.slime_walls  = lvl["slime_walls"]
        self.saws         = [Saw(s) for s in lvl["saws"]]
        self.lasers       = [Laser(l) for l in lvl["lasers"]]
        self.crushers     = [Crusher(c) for c in lvl["crushers"]]
        self.spikes       = [Spike(s) for s in lvl["spikes"]]
        self.wind_zones   = [WindZone(w) for w in lvl["wind_zones"]]
        self.boost_pads   = [BoostPad(b) for b in lvl["boost_pads"]]
        self.moving_plats = [MovingPlatform(m) for m in lvl["moving_platforms"]]
        self.acid_pools   = [AcidPool(r) for r in lvl.get("acid_pools", [])]
        self.moving_spikes= [MovingSpike(s) for s in lvl.get("moving_spikes", [])]
        self.orbs         = [SlimeOrb(x, y) for x, y in lvl.get("orbs", [])]
        self.goal         = SlimeQueen(*lvl["goal"])
        sx, sy = lvl["start"]
        self.player       = Player(sx, sy)
        self.respawn      = (sx, sy)
        # Level name intro
        self.intro_timer  = 120
        self.level_key    = f"{lvl.get('world',0)}_{lvl.get('number',self.level_index+1)}"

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
        """Standalone run (used if called directly)."""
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

        # Intro countdown (freezes player briefly)
        if self.intro_timer > 0:
            self.intro_timer -= 1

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
        for ap in self.acid_pools:
            ap.update()
        for ms in self.moving_spikes:
            ms.update()
        for orb in self.orbs:
            orb.update()

        # Player (freeze during intro)
        if self.intro_timer <= 0:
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
            # Moving spikes
            for ms in self.moving_spikes:
                if ms.collides(self.player.rect):
                    self.kill_player(); return None
            # Acid
            for ap in self.acid_pools:
                if ap.collides(self.player.rect):
                    self.kill_player(); return None
            # OOB
            if self.player.rect.top > HEIGHT + 50:
                self.kill_player(); return None

        # Orb collection
        for orb in self.orbs:
            if orb.collides(self.player.rect):
                orb.collect()

        # Goal
        if self.goal.collides(self.player.rect):
            self.player.won = True
            self.state = "won"
            self.win_timer = 60
            final_time = self.run_ticks
            existing = SAVE.best_times.get(self.level_key, None)
            if existing is None or final_time < existing:
                SAVE.best_times[self.level_key] = final_time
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

        # Acid pools
        for ap in self.acid_pools:
            ap.draw(screen)

        # Spikes
        for spike in self.spikes:
            spike.draw(screen)

        # Moving spikes
        for ms in self.moving_spikes:
            ms.draw(screen)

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

        # Orbs
        for orb in self.orbs:
            orb.draw(screen)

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
        # Level name intro overlay
        if self.intro_timer > 0:
            fade = min(255, self.intro_timer * 6) if self.intro_timer < 40 else 255
            s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, min(160, fade)))
            screen.blit(s, (0, 0))
            world_n = self.lvl.get("world", 1)
            lvl_n   = self.lvl.get("number", self.level_index + 1)
            top_txt = font_med.render(f"World {world_n}", True, (100, 200, 100))
            bot_txt = font_lg.render(self.lvl["name"], True, LIME)
            screen.blit(top_txt, (WIDTH//2 - top_txt.get_width()//2, HEIGHT//2 - 60))
            screen.blit(bot_txt, (WIDTH//2 - bot_txt.get_width()//2, HEIGHT//2 - 20))

        # Level name top-left
        lname = font_sm.render(
            f"W{self.lvl.get('world',1)}-{self.lvl.get('number',self.level_index+1)}: {self.lvl['name']}",
            True, (160, 230, 160))
        screen.blit(lname, (10, 8))

        # Orb indicators top-center
        orb_total = len(self.orbs)
        if orb_total > 0:
            ox = WIDTH//2 - (orb_total * 22)//2
            for i, orb in enumerate(self.orbs):
                color = LIME if orb.collected else (40, 80, 40)
                pygame.draw.circle(screen, color, (ox + i * 22, 12), 7)
                pygame.draw.circle(screen, (80, 200, 80), (ox + i * 22, 12), 7, 2)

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


# ── World Select Screen ────────────────────────────────────────────────────
class WorldSelectScreen:
    def __init__(self):
        self.cursor = 0
        self.anim   = 0.0

    def run(self) -> str:
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        self.cursor = max(0, self.cursor - 1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.cursor = min(1, self.cursor + 1)
                    elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                        if self.cursor == 0:
                            return 1
                        elif SAVE.world2_unlocked:
                            return 2
                    elif event.key == pygame.K_ESCAPE:
                        return "menu"
            self.anim += 0.04
            self.draw()
            pygame.display.flip()

    def draw(self):
        screen.fill(BG_COL)
        title = font_lg.render("SELECT WORLD", True, LIME)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 40))

        worlds = [
            {"name": "World 1", "sub": "The Sewers", "color": (40,160,40), "locked": False},
            {"name": "World 2", "sub": "The Factory", "color": (180,80,20), "locked": not SAVE.world2_unlocked},
        ]
        for i, w in enumerate(worlds):
            x = 120 + i * 380
            y = 160
            sel = (i == self.cursor)
            pulse = int(math.sin(self.anim * 3) * 6) if sel else 0
            card_color = w["color"] if not w["locked"] else (40,40,40)
            border_color = LIME if sel else (80,80,80)
            card = pygame.Rect(x - 10, y - 10 + pulse, 240, 300)
            pygame.draw.rect(screen, card_color, card, border_radius=12)
            pygame.draw.rect(screen, border_color, card, 3, border_radius=12)

            wn = font_med.render(w["name"], True, WHITE if not w["locked"] else (60,60,60))
            ws = font_sm.render(w["sub"], True, (200,200,200) if not w["locked"] else (60,60,60))
            screen.blit(wn, (card.centerx - wn.get_width()//2, card.y + 20))
            screen.blit(ws, (card.centerx - ws.get_width()//2, card.y + 58))

            if w["locked"]:
                lk = font_med.render("LOCKED", True, (120,40,40))
                screen.blit(lk, (card.centerx - lk.get_width()//2, card.centery - 10))
                req = font_sm.render("Clear World 1", True, (100,60,60))
                screen.blit(req, (card.centerx - req.get_width()//2, card.centery + 20))
            else:
                wnum = 1 if i == 0 else 2
                done = sum(1 for j in range(12) if f"{wnum}_{j+1}" in SAVE.best_times)
                prog = font_sm.render(f"{done}/12 levels", True, (180,255,180))
                screen.blit(prog, (card.centerx - prog.get_width()//2, card.y + 90))

        hint = font_sm.render("Left/Right: Select  Enter/Z: Confirm  ESC: Back", True, (60,100,60))
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 28))


# ── Level Select Screen ────────────────────────────────────────────────────
class LevelSelectScreen:
    def __init__(self, world: int):
        self.world  = world
        self.cursor = 0
        self.anim   = 0.0
        # Find first uncompleted level
        for i in range(12):
            if f"{world}_{i+1}" not in SAVE.best_times:
                self.cursor = i
                break

    def run(self) -> int:
        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.cursor = min(11, self.cursor + 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.cursor = max(0, self.cursor - 1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.cursor = min(11, self.cursor + 4)
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        self.cursor = max(0, self.cursor - 4)
                    elif event.key in (pygame.K_RETURN, pygame.K_z, pygame.K_SPACE):
                        return self.cursor
                    elif event.key == pygame.K_ESCAPE:
                        return "back"
            self.anim += 0.05
            self.draw()
            pygame.display.flip()

    def draw(self):
        screen.fill(BG_COL)
        wnames = {1: "World 1: The Sewers", 2: "World 2: The Factory"}
        title = font_lg.render(wnames.get(self.world, ""), True, LIME)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))

        # 4 columns x 3 rows of level nodes
        cols, rows = 4, 3
        nw, nh = 160, 100
        pad_x  = (WIDTH - cols * nw) // 2
        pad_y  = 90

        for i in range(12):
            col = i % cols
            row = i // cols
            nx  = pad_x + col * nw + nw//2
            ny  = pad_y + row * nh + nh//2
            sel = (i == self.cursor)
            key = f"{self.world}_{i+1}"
            done = key in SAVE.best_times
            g    = SAVE.best_times.get(key)

            pulse = int(math.sin(self.anim * 4) * 4) if sel else 0
            r = 28 + pulse
            color = GREEN if done else ((80,80,80))
            border = GOLD if sel else (LIME if done else (60,60,60))
            pygame.draw.circle(screen, color, (nx, ny), r)
            pygame.draw.circle(screen, border, (nx, ny), r, 3)

            num = font_sm.render(str(i+1), True, WHITE)
            screen.blit(num, (nx - num.get_width()//2, ny - num.get_height()//2))

            if done and g:
                gr = grade(g)
                gc = {"S":GOLD,"A":(220,220,80),"B":(100,200,200),"C":(180,180,180),"D":(150,100,100)}.get(gr,WHITE)
                gs = font_sm.render(gr, True, gc)
                screen.blit(gs, (nx - gs.get_width()//2, ny + r + 2))

        # Level name preview
        lvl = WORLD_LEVELS[self.world][self.cursor]
        nm  = font_med.render(lvl["name"], True, LIME)
        screen.blit(nm, (WIDTH//2 - nm.get_width()//2, HEIGHT - 60))

        hint = font_sm.render("Arrows: Navigate  Enter/Z: Play  ESC: Back", True, (60,100,60))
        screen.blit(hint, (WIDTH//2 - hint.get_width()//2, HEIGHT - 28))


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
        """World select → level select → play. Returns 'menu' or 'quit'."""
        while True:
            ws = WorldSelectScreen()
            world = ws.run()
            if world == "quit":  return "quit"
            if world == "menu":  return "menu"

            result = self._play_world(world)
            if result == "quit":  return "quit"
            if result == "menu":  return "menu"
            # "world_complete" → loop back to world select

    def _play_world(self, world: int) -> str:
        while True:
            ls = LevelSelectScreen(world)
            level_local = ls.run()   # 0-11 index within world
            if level_local == "quit":  return "quit"
            if level_local == "menu":  return "menu"
            if level_local == "back":  return "world_complete"

            global_idx = (world - 1) * 12 + level_local
            result = self._run_level(global_idx)
            if result == "quit":  return "quit"
            if result == "menu":  return "menu"
            # "done" → back to level select

            # Check world 2 unlock
            if world == 1:
                w1_done = all(f"1_{i+1}" in SAVE.best_times for i in range(12))
                if w1_done:
                    SAVE.world2_unlocked = True
                    SAVE.save()

    def _run_level(self, global_idx: int) -> str:
        game = GameLevel(global_idx)
        while True:
            clock.tick(FPS)
            keys = pygame.key.get_pressed()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "menu"
                    now = pygame.time.get_ticks()
                    tap = None
                    if event.key in (pygame.K_RIGHT, pygame.K_d): tap = 1
                    elif event.key in (pygame.K_LEFT, pygame.K_a): tap = -1
                    if tap is not None and not game.player.dead and not game.player.won:
                        if game.player.last_tap_dir == tap and now - game.player.last_tap_time < 200:
                            game.player.trigger_dash(tap)
                            game.player.last_tap_dir = 0
                        else:
                            game.player.last_tap_dir  = tap
                            game.player.last_tap_time = now

            result = game.update(keys)
            game.draw()
            pygame.display.flip()
            if result == "won":
                break

        elapsed_ms = game.run_ticks
        deaths     = game.deaths
        key        = game.level_key
        best_ms    = SAVE.best_times.get(key)
        self.total_deaths += deaths
        self.total_ms     += elapsed_ms

        lc = LevelCompleteScreen(global_idx, elapsed_ms, deaths, best_ms)
        lc_result = lc.run()
        if lc_result == "quit": return "quit"
        if lc_result == "menu": return "menu"
        return "done"


# ── Entry Point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    App().run()
