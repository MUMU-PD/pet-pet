"""
Windows Desktop Pet - Clawd the Pixel Pet
Python + Tkinter implementation
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import time
import os
from datetime import datetime, date

# ─── Configuration ───────────────────────────────────────────────

PIXEL_SIZE = 8          # Each pixel block in pixels
SCREEN_SCALE = 1        # Multiplier for pixel_size (increase for bigger pet)

# Colors — warm orange, matching the original palette
BODY_COLOR = "#e07a5f"
BODY_ANGRY = "#c0392b"  # Red tint for angry state
BODY_DARK = "#c4654d"
BODY_LIGHT = "#f09080"
EYE_WHITE = "#ffffff"
EYE_PUPIL = "#2d1b14"
LEG_COLOR = "#e07a5f"
LEG_DARK = "#c4654d"
CUP_COLOR = "#60a5fa"   # Blue cup for drinking state
BG_TRANSPARENT = "#000000"  # Transparent color key
FIREWORK_COLORS = ["#ff6b9d", "#c084fc", "#fb923c", "#facc15", "#67e8f9", "#f97316"]
CHECKIN_BG = "#fef3c7"
CHECKIN_BAR = "#e07a5f"
CHECKIN_COMPLETE = "#34d399"

# Animation timing
ANIM_FRAME_MS = 200     # Milliseconds between animation frames
ANIM_MIN_DURATION = 3000  # Min milliseconds per state
ANIM_MAX_DURATION = 8000  # Max milliseconds per state

# Mood system: derived from daily reminder completion
# 0.0-0.33 → grumpy (unhappy), 0.34-0.66 → neutral, 0.67+ → happy
MOOD_GRUMPY = "grumpy"
MOOD_NEUTRAL = "neutral"
MOOD_HAPPY = "happy"

# ─ Sprite Data (12 columns x 8 rows) ───────────────────────────
# 1 = body, 2 = eye white, 3 = pupil (narrow slit), 4 = leg,
# 5 = cup, 6 = arm/nub, 0 = transparent
# Reference: compact wide pink blob with narrow slit eyes

SPRITES = {
    # ─ Idle: wide compact pink blob, narrow slit eyes ─
    "idle": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "idle_blink": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,3,3,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Walk cycle ──
    "walk1": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [4,0,0,0,0,0,0,0,0,0,0,4],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "walk2": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    #  Wave: one arm raised ──
    "wave": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,6,0,0,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,0,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Sleep: eyes closed ──
    "sleep": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,3,3,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Excited: legs spread wide ──
    "excited": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [4,0,4,0,0,0,0,0,4,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Eating: arms up with food ──
    "eat1": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,6,0,0,6,0,0,0,0],
        [0,0,0,0,1,3,1,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,1,0,0],
        [0,0,0,0,1,1,1,1,1,0,0,0],
        [0,0,0,0,0,1,1,1,0,0,0,0],
        [0,0,0,0,0,4,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "eat2": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,6,0,0,6,0,0,0,0],
        [0,0,0,0,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,3,1,3,1,1,0,0],
        [0,0,0,0,1,1,1,1,1,0,0,0],
        [0,0,0,0,0,1,1,1,0,0,0,0],
        [0,0,0,0,0,4,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Angry: arms raised aggressively ──
    "angry": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,6,0,1,1,1,1,0,6,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "angry_blink": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,6,0,1,1,1,1,0,6,0,0],
        [0,0,0,1,3,3,3,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    #  Swim: horizontal movement ──
    "swim1": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,1,1,1,1,1,1,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,1,0,0],
        [0,0,0,0,1,0,0,1,1,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "swim2": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,1,1,1,1,1,1,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,1,0,0],
        [0,0,0,0,1,0,0,1,1,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Hurt: tucked in ──
    "hurt": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,1,1,1,1,0,0,0],
        [0,0,0,0,1,3,1,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,1,0,0],
        [0,0,0,0,1,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "hurt_blink": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,1,1,1,1,0,0,0],
        [0,0,0,0,1,3,3,3,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,1,0,0],
        [0,0,0,0,1,1,1,1,1,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Happy: curved eyes ─
    "happy": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "happy_blink": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,3,3,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ Grumpy: frowning ─
    "grumpy": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,0,0,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "grumpy_blink": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,3,3,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,0,0,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ NEW: Drinking water ─
    "drink1": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,5,0,0,0],
        [0,6,0,1,1,1,1,5,5,0,0,0],
        [0,0,0,1,1,1,1,5,0,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "drink2": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,1,1,5,5,0,0,0],
        [0,0,0,0,1,1,1,5,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ NEW: Standing walk (energetic) ──
    "stand_walk1": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,0,4,0,0,0,0,0,0,4,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "stand_walk2": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,3,1,1,3,1,0,0,0],
        [0,6,0,1,1,1,1,1,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,4,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],

    # ─ NEW: Gazing into distance (arm shielding eyes) ──
    "gaze": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,3,1,3,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    "gaze_blink": [
        [0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,3,3,3,1,0,6,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,1,1,1,1,1,1,0,0,0],
        [0,0,0,0,1,1,1,1,0,0,0,0],
        [0,4,0,0,4,0,0,4,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0],
    ],
}


# ─── Sprite Renderer ─────────────────────────────────────────────

class SpriteRenderer:
    """Draws pixel art sprites onto a tkinter PhotoImage."""

    def __init__(self, cols=12, rows=8, pixel_size=8):
        self.cols = cols
        self.rows = rows
        self.pixel_size = pixel_size
        self.width = cols * pixel_size
        self.height = rows * pixel_size
        self.photo = tk.PhotoImage(width=self.width, height=self.height)

    def draw_sprite(self, sprite_data, pixel_size=None, body_color_override=None):
        """Clear and redraw the sprite from grid data."""
        ps = pixel_size or self.pixel_size
        bc = body_color_override or BODY_COLOR
        # Reset to transparent
        self.photo = tk.PhotoImage(width=self.width, height=self.height)
        # Draw pixels - PhotoImage.put uses (color, (x1,y1,x2,y2)) tuple arg
        for row_idx, row in enumerate(sprite_data):
            for col_idx, cell in enumerate(row):
                if cell == 0:
                    continue
                x = col_idx * ps
                y = row_idx * ps
                if cell == 1:
                    color = bc
                elif cell == 2:
                    color = EYE_WHITE
                elif cell == 3:
                    color = EYE_PUPIL
                elif cell == 4:
                    color = LEG_DARK
                elif cell == 5:
                    color = CUP_COLOR
                elif cell == 6:
                    color = BODY_LIGHT  # arm/nub uses lighter shade
                else:
                    color = bc
                self.photo.put(color, (x, y, x + ps, y + ps))

    def get_image(self):
        return self.photo


# ─── Fireworks Effect ────────────────────────────────────────────

class FireworkEffect:
    """8-directional particle firework, like the Claude star logo."""

    # 8 directions: up, up-right, right, down-right, down, down-left, left, up-left
    DIRECTIONS = [
        (0, -1), (1, -1), (1, 0), (1, 1),
        (0, 1), (-1, 1), (-1, 0), (-1, -1),
    ]

    def __init__(self, canvas, center_x, center_y):
        self.canvas = canvas
        self.cx = center_x
        self.cy = center_y
        self.particles = []
        self.running = True
        self.frame_count = 0

    def launch(self):
        """Start the firework animation."""
        for i, (dx, dy) in enumerate(self.DIRECTIONS):
            color = FIREWORK_COLORS[i % len(FIREWORK_COLORS)]
            # Each ray has a trail of particles
            for j in range(12):
                px = self.cx + dx * j * 4
                py = self.cy + dy * j * 4
                life = 30 - j * 2  # frames left
                size = max(1, 3 - j // 4)
                self.particles.append({
                    "x": px, "y": py,
                    "dx": dx * 1.5, "dy": dy * 1.5,
                    "life": life, "max_life": life,
                    "color": color, "size": size,
                    "trail": [],
                })

        self._animate()

    def _animate(self):
        if not self.running:
            return

        self.frame_count += 1
        alive = []
        for p in self.particles:
            # Save trail position
            p["trail"].append((p["x"], p["y"]))
            if len(p["trail"]) > 4:
                p["trail"].pop(0)

            # Move
            p["x"] += p["dx"]
            p["y"] += p["dy"]
            p["life"] -= 1

            if p["life"] <= 0:
                # Remove old particle
                continue

            # Draw trail
            for ti, (tx, ty) in enumerate(p["trail"]):
                alpha = ti / len(p["trail"]) * 0.5
                self.canvas.create_rectangle(
                    tx - p["size"], ty - p["size"],
                    tx + p["size"], ty + p["size"],
                    fill=p["color"], outline="",
                )

            # Draw main particle
            self.canvas.create_oval(
                p["x"] - p["size"], p["y"] - p["size"],
                p["x"] + p["size"], p["y"] + p["size"],
                fill=p["color"], outline="",
            )

            alive.append(p)

        self.particles = alive

        if alive:
            self.canvas.after(50, self._animate)
        else:
            self.running = False


# ─── Daily Reminder Manager ──────────────────────────────────────

class CheckinManager:
    """Manages daily reminders with persistence."""

    DATA_FILE = "checkin_data.json"

    def __init__(self):
        self.goals = self._load()
        if self.goals is None:
            # Default daily reminders
            self.goals = [
                {"name": "喝水", "icon": "💧", "done_today": False},
                {"name": "起来走走", "icon": "🚶", "done_today": False},
                {"name": "眺望远处", "icon": "👀", "done_today": False},
            ]
            self._save()
        else:
            # Reset if it's a new day
            self._check_new_day()

    def _load(self):
        try:
            with open(self.DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None

    def _save(self):
        with open(self.DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.goals, f, ensure_ascii=False, indent=2)

    def _check_new_day(self):
        """Reset all reminders if it's a new day."""
        today = self.get_today()
        needs_reset = False
        for goal in self.goals:
            if goal.get("last_date") != today:
                needs_reset = True
                break
        if needs_reset:
            self.reset_daily()

    def get_today(self):
        return date.today().isoformat()

    def reset_daily(self):
        """Reset all reminders for a new day."""
        today = self.get_today()
        for goal in self.goals:
            goal["done_today"] = False
            goal["last_date"] = today
        self._save()

    def check_in(self, goal_idx):
        """Mark a reminder as done today."""
        goal = self.goals[goal_idx]
        if not goal.get("done_today", False):
            goal["done_today"] = True
            goal["last_date"] = self.get_today()
            self._save()
            return True
        return False

    def is_done_today(self, goal_idx):
        return self.goals[goal_idx].get("done_today", False)

    def progress(self):
        """Return fraction of reminders completed today."""
        if not self.goals:
            return 0.0
        done = sum(1 for g in self.goals if g.get("done_today", False))
        return done / len(self.goals)

    def all_done(self):
        """Check if all reminders are completed today."""
        return all(g.get("done_today", False) for g in self.goals)

    def add_goal(self, name, icon="⭐"):
        self.goals.append({"name": name, "icon": icon, "done_today": False, "last_date": self.get_today()})
        self._save()

    def remove_goal(self, idx):
        if 0 <= idx < len(self.goals):
            self.goals.pop(idx)
            self._save()


# ─── Main Application ──────────────────────────────────────────

class DesktopPet:
    # Sprite grid dimensions
    SPRITE_COLS = 12
    SPRITE_ROWS = 8

    def __init__(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)  # No title bar
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 1.0)
        self.root.attributes("-toolwindow", True)  # Remove from taskbar
        self.root.configure(bg=BG_TRANSPARENT)

        # Make window truly transparent to clicks
        try:
            self.root.attributes("-transparentcolor", BG_TRANSPARENT)
        except Exception:
            pass

        # Canvas for drawing
        ps = PIXEL_SIZE * SCREEN_SCALE
        self.crab_w = self.SPRITE_COLS * ps
        self.crab_h = self.SPRITE_ROWS * ps
        self.canvas = tk.Canvas(
            self.root, width=int(self.crab_w), height=int(self.crab_h),
            bg=BG_TRANSPARENT, highlightthickness=0,
        )
        self.canvas.pack()

        # Renderer
        self.renderer = SpriteRenderer(
            cols=self.SPRITE_COLS, rows=self.SPRITE_ROWS, pixel_size=ps,
        )

        # Animation state
        self.current_state = "idle"
        self.anim_frame = 0
        self.state_timer = 0
        self.next_state_time = ANIM_MAX_DURATION
        self.is_blinking = False
        self.blink_timer = 0

        # Mood system
        self.mood = MOOD_NEUTRAL
        self.mood_history = []  # Track recent moods for variety

        # Drag state
        self.drag_x = 0
        self.drag_y = 0
        self.dragging = False

        # Position crab in center of screen
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(
            f"{int(self.crab_w)}x{int(self.crab_h)}+"
            f"{sw//2 - int(self.crab_w)//2}+{sh//2 - int(self.crab_h)//2}"
        )

        # Daily reminders
        self.checkin = CheckinManager()
        self.show_checkin = False
        self.checkin_window = None

        # Bindings
        self.canvas.bind("<ButtonPress-1>", self._on_press)
        self.canvas.bind("<B1-Motion>", self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Double-Button-1>", self._on_double_click)
        self.canvas.bind("<ButtonPress-3>", self._on_right_click)

        # Draw initial sprite
        self._draw_sprite("idle")

        # Start animation loop
        self._animation_loop()

    def _draw_sprite(self, state_name, body_color_override=None):
        """Draw the current sprite state."""
        sprite_key = state_name
        # Handle blink variant
        blink_map = {
            "idle": "idle_blink",
            "angry": "angry_blink",
            "hurt": "hurt_blink",
            "happy": "happy_blink",
            "grumpy": "grumpy_blink",
            "gaze": "gaze_blink",
        }
        if state_name in blink_map and self.is_blinking:
            sprite_key = blink_map[state_name]
        elif state_name == "sleep":
            sprite_key = "sleep"

        sprite_data = SPRITES.get(sprite_key, SPRITES["idle"])
        self.renderer.draw_sprite(sprite_data, body_color_override=body_color_override)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.renderer.get_image())

    def _animation_loop(self):
        """Main animation loop - handles state transitions and rendering."""
        now = time.time() * 1000  # ms

        # Blink logic (random blink every 3-6 seconds)
        if not self.is_blinking and self.current_state in ("idle", "gaze", "grumpy", "happy"):
            self.blink_timer += ANIM_FRAME_MS
            if self.blink_timer > 3000 + random.randint(0, 3000):
                self.is_blinking = True
                self._draw_sprite(self.current_state)
                self.root.after(150, self._unblink)

        # Advance animation frame
        self.anim_frame += 1

        # Determine body color based on mood
        body_color = BODY_COLOR
        if self.current_state == "angry":
            body_color = BODY_ANGRY

        # Multi-frame animations
        if self.current_state in ("walk1", "walk2"):
            if self.anim_frame % 2 == 0:
                next_frame = "walk2" if self.current_state == "walk1" else "walk1"
                self._draw_sprite(next_frame, body_color_override=body_color)
        elif self.current_state in ("stand_walk1", "stand_walk2"):
            if self.anim_frame % 2 == 0:
                next_frame = "stand_walk2" if self.current_state == "stand_walk1" else "stand_walk1"
                self._draw_sprite(next_frame, body_color_override=body_color)
        elif self.current_state in ("eat1", "eat2"):
            if self.anim_frame % 3 == 0:
                next_frame = "eat2" if self.current_state == "eat1" else "eat1"
                self._draw_sprite(next_frame, body_color_override=body_color)
        elif self.current_state in ("swim1", "swim2"):
            if self.anim_frame % 2 == 0:
                next_frame = "swim2" if self.current_state == "swim1" else "swim1"
                self._draw_sprite(next_frame, body_color_override=body_color)
        elif self.current_state in ("drink1", "drink2"):
            if self.anim_frame % 4 == 0:
                next_frame = "drink2" if self.current_state == "drink1" else "drink1"
                self._draw_sprite(next_frame, body_color_override=body_color)
        elif self.current_state == "wave":
            if self.anim_frame % 3 == 0:
                if self.is_blinking:
                    self._draw_sprite("wave", body_color_override=body_color)
                else:
                    self._draw_sprite("idle_blink", body_color_override=body_color)

        # Check if state duration exceeded
        if now - self.state_timer > self.next_state_time:
            self._switch_state()

        self.root.after(ANIM_FRAME_MS, self._animation_loop)

    def _unblink(self):
        self.is_blinking = False
        self.blink_timer = 0
        self._draw_sprite(self.current_state)

    def _calculate_mood(self):
        """Calculate mood based on daily reminder progress."""
        if not hasattr(self, 'checkin') or not self.checkin.goals:
            return MOOD_NEUTRAL
        avg = self.checkin.progress()
        if avg >= 0.67:
            return MOOD_HAPPY
        elif avg <= 0.33:
            return MOOD_GRUMPY
        return MOOD_NEUTRAL

    def _switch_state(self):
        """Randomly switch to a new animation state (all states available)."""
        # All states always available, no mood filtering
        all_states = [
            "idle", "walk1", "swim1", "eat1",  # base
            "wave", "sleep", "excited",          # actions
            "happy", "grumpy", "angry",          # emotions
            "drink1", "stand_walk1", "gaze",     # special
        ]

        # Rare state: hurt (5% chance to include)
        if random.random() < 0.05:
            all_states.append("hurt")

        # Pick a state different from current for variety
        candidates = [s for s in all_states if s != self.current_state]
        if not candidates:
            candidates = all_states
        new_state = random.choice(candidates)

        self.current_state = new_state
        self.anim_frame = 0
        self.state_timer = time.time() * 1000
        self.next_state_time = random.randint(ANIM_MIN_DURATION, ANIM_MAX_DURATION)

        # Draw initial frame for the new state
        if new_state in ("walk1", "walk2"):
            self._draw_sprite("walk1")
        elif new_state in ("stand_walk1", "stand_walk2"):
            self._draw_sprite("stand_walk1")
        elif new_state == "wave":
            self.is_blinking = False
            self._draw_sprite("wave")
        elif new_state == "excited":
            self.is_blinking = False
            self._draw_sprite("excited")
        elif new_state == "sleep":
            self.is_blinking = False
            self._draw_sprite("sleep")
            self.root.after(4000, lambda: self._wake_up())
        elif new_state in ("eat1", "eat2"):
            self.is_blinking = False
            self._draw_sprite("eat1")
        elif new_state in ("swim1", "swim2"):
            self.is_blinking = False
            self._draw_sprite("swim1")
        elif new_state == "angry":
            self.is_blinking = False
            self._draw_sprite("angry")
        elif new_state == "happy":
            self.is_blinking = False
            self._draw_sprite("happy")
        elif new_state == "grumpy":
            self.is_blinking = False
            self._draw_sprite("grumpy")
        elif new_state == "hurt":
            self.is_blinking = False
            self._draw_sprite("hurt")
            self.root.after(3000, lambda: self._recover_from_hurt())
        elif new_state in ("drink1", "drink2"):
            self.is_blinking = False
            self._draw_sprite("drink1")
        elif new_state == "gaze":
            self.is_blinking = False
            self._draw_sprite("gaze")

    def _wake_up(self):
        self.current_state = "idle"
        self._draw_sprite("idle")

    def _recover_from_hurt(self):
        """Recover from hurt state back to idle."""
        self.current_state = "idle"
        self._draw_sprite("idle")

    # ─── Drag ──────────────────────────────────────────────────────

    def _on_press(self, event):
        self.drag_x = event.x_root
        self.drag_y = event.y_root
        self.dragging = True

    def _on_drag(self, event):
        if not self.dragging:
            return
        dx = event.x_root - self.drag_x
        dy = event.y_root - self.drag_y
        x = self.root.winfo_x() + dx
        y = self.root.winfo_y() + dy
        self.root.geometry(f"+{x}+{y}")
        self.drag_x = event.x_root
        self.drag_y = event.y_root

    def _on_release(self, event):
        self.dragging = False

    # ─── Double-click fireworks ────────────────────────────────────

    def _on_double_click(self, event):
        cx = int(self.crab_w) // 2
        cy = int(self.crab_h) // 2
        fw = FireworkEffect(self.canvas, cx, cy)
        fw.launch()

        # Excited based on current mood
        old_state = self.current_state
        if self.mood == MOOD_HAPPY:
            self.current_state = "excited"
        else:
            self.current_state = "happy"
        self.is_blinking = False
        self._draw_sprite(self.current_state)
        self.root.after(2000, lambda: self._switch_state())

    # ─── Right-click menu ──────────────────────────────────────────

    def _on_right_click(self, event):
        # Show popup menu
        menu = tk.Menu(self.root, tearoff=0, bg="#ffffff", fg="#374151", font=("Microsoft YaHei", 10))
        menu.add_command(label="提醒打卡", command=self.toggle_checkin)
        menu.add_separator()
        menu.add_command(label="退出", command=self._quit)
        menu.post(event.x_root, event.y_root)

    def _quit(self):
        self.root.destroy()

    def toggle_checkin(self):
        if self.show_checkin:
            self.hide_checkin()
            return

        # Create check-in overlay window
        ww, wh = 300, 260
        pw, ph = self.root.winfo_x(), self.root.winfo_y()
        wx = pw + int(self.crab_w) + 10
        wy = ph

        # Keep on screen
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        if wx + ww > sw:
            wx = pw - ww - 10
        if wy + wh > sh:
            wy = sh - wh - 10

        self.checkin_window = tk.Toplevel(self.root)
        self.checkin_window.overrideredirect(True)
        self.checkin_window.attributes("-topmost", True)
        self.checkin_window.geometry(f"{ww}x{wh}+{wx}+{wy}")
        self.checkin_window.configure(bg="#faf5ff")

        # Title
        title_label = tk.Label(
            self.checkin_window, text="✨ 今日提醒", font=("Microsoft YaHei", 13, "bold"),
            bg="#faf5ff", fg="#7c3aed",
        )
        title_label.pack(pady=(10, 2), fill="x")

        # Subtitle: progress
        done = sum(1 for g in self.checkin.goals if g.get("done_today", False))
        total = len(self.checkin.goals)
        sub_label = tk.Label(
            self.checkin_window, text=f"已完成 {done}/{total} 项",
            font=("Microsoft YaHei", 9), bg="#faf5ff", fg="#9ca3af",
        )
        sub_label.pack(pady=(0, 5))

        close_btn = tk.Button(
            self.checkin_window, text="✕", font=("Microsoft YaHei", 10),
            bg="#faf5ff", fg="#999", bd=0, cursor="hand2",
            command=self.hide_checkin,
        )
        close_btn.place(x=ww - 24, y=6)

        # Reminders
        frame = tk.Frame(self.checkin_window, bg="#faf5ff")
        frame.pack(fill="both", expand=True, padx=12, pady=2)

        for idx, goal in enumerate(self.checkin.goals):
            self._create_reminder_widget(frame, idx, goal)

        # Add reminder button
        add_btn = tk.Button(
            frame, text="+ 添加提醒", font=("Microsoft YaHei", 9),
            bg="#ede9fe", fg="#7c3aed", bd=0, cursor="hand2",
            relief="flat", command=self._add_reminder_dialog,
        )
        add_btn.pack(pady=(6, 0))

        self.show_checkin = True

    def hide_checkin(self):
        if self.checkin_window:
            self.checkin_window.destroy()
            self.checkin_window = None
        self.show_checkin = False

    def _create_reminder_widget(self, parent, idx, goal):
        f = tk.Frame(parent, bg="#ffffff", bd=0,
                     highlightbackground="#e5e7eb", highlightthickness=1)
        f.pack(fill="x", pady=3)
        f.pack_propagate(False)
        f.configure(height=44)

        icon = goal.get("icon", "⭐")
        name = goal.get("name", "提醒")
        done = goal.get("done_today", False)

        # Icon + Name
        info_frame = tk.Frame(f, bg="#ffffff")
        info_frame.pack(side="left", fill="y", padx=8, pady=6)

        tk.Label(info_frame, text=f"{icon} {name}", font=("Microsoft YaHei", 10),
                 bg="#ffffff", fg="#374151").pack(side="left")

        # Check-in button
        if done:
            btn_text = "已完成 ✓"
            btn_bg = "#d1fae5"
            btn_fg = "#065f46"
        else:
            btn_text = "打卡!"
            btn_bg = "#fef3c7"
            btn_fg = "#92400e"

        btn = tk.Button(
            f, text=btn_text, font=("Microsoft YaHei", 9, "bold"),
            bg=btn_bg, fg=btn_fg, bd=0, cursor="hand2",
            relief="flat",
            command=lambda i=idx: self._do_checkin(i),
        )
        btn.place(relx=0.75, rely=0.15)

        # Remove button (small x)
        rm = tk.Button(
            f, text="", font=("Microsoft YaHei", 7),
            bg="#ffffff", fg="#ccc", bd=0, cursor="hand2",
            command=lambda i=idx: self._remove_reminder(i),
        )
        rm.place(relx=0.95, rely=0.1)

    def _do_checkin(self, idx):
        if self.checkin.is_done_today(idx):
            return
        success = self.checkin.check_in(idx)
        if success:
            # Celebration!
            self._celebrate()
            # Refresh checkin window
            self.hide_checkin()
            self.root.after(100, lambda: self.toggle_checkin())

    def _celebrate(self):
        """Mini celebration - pet jumps and sparkles."""
        old_y = self.root.winfo_y()
        # Jump animation
        x = self.root.winfo_x()
        for dy in [-4, -8, -12, -8, -4, 0]:
            self.root.geometry(f"+{x}+{old_y + dy}")
            self.root.update()
            self.root.after(50)
        self.root.geometry(f"+{x}+{old_y}")

        # Sparkle effect on pet
        cx = int(self.crab_w) // 2
        cy = int(self.crab_h) // 2
        for _ in range(12):
            sx = cx + random.randint(-40, 40)
            sy = cy + random.randint(-30, 30)
            color = random.choice(FIREWORK_COLORS)
            self.canvas.create_oval(sx-2, sy-2, sx+2, sy+2, fill=color, outline="", tags="sparkle")
        self.root.after(2000, lambda: self.canvas.delete("sparkle"))

    def _add_reminder_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("添加提醒")
        dlg.geometry("280x160")
        dlg.transient(self.root)
        dlg.grab_set()
        dlg.configure(bg="#faf5ff")
        dlg.focus_set()

        tk.Label(dlg, text="提醒内容:", bg="#faf5ff", font=("Microsoft YaHei", 10)).pack(pady=(15, 4))
        entry = tk.Entry(dlg, width=28, font=("Microsoft YaHei", 10))
        entry.pack()
        entry.focus_set()

        tk.Label(dlg, text="图标 (可选, 如 💧🏃📚):", bg="#faf5ff", font=("Microsoft YaHei", 9)).pack(pady=(8, 4))
        icon_entry = tk.Entry(dlg, width=10, font=("Microsoft YaHei", 12))
        icon_entry.pack()

        def on_ok():
            name = entry.get().strip()
            if not name:
                return
            icon = icon_entry.get().strip() or "⭐"
            self.checkin.add_goal(name, icon)
            dlg.destroy()
            self.hide_checkin()
            self.root.after(100, lambda: self.toggle_checkin())

        tk.Button(dlg, text="确定", font=("Microsoft YaHei", 10), bg="#8b5cf6", fg="white",
                  bd=0, cursor="hand2", command=on_ok).pack(pady=(10, 0))

        # Enter key
        dlg.bind("<Return>", lambda e: on_ok())

    def _remove_reminder(self, idx):
        if messagebox.askyesno("确认", "确定删除这个提醒吗？"):
            self.checkin.remove_goal(idx)
            self.hide_checkin()
            self.root.after(100, lambda: self.toggle_checkin())


# ─── Entry Point ─────────────────────────────────────────────────

if __name__ == "__main__":
    random.seed()
    app = DesktopPet()
    app.root.mainloop()
