#!/usr/bin/env python3
import numpy as np
import argparse
import json
import re
import shutil
import time
import sys
from pathlib import Path

CHARS = np.array(list(' .,:;irsXA253hMHGS#9B&@'))
DEFAULTS = {'planet_color': '#FFFFFF', 'inner_ring_color': '#FFFFFF', 'outer_ring_color': '#FFFFFF', 'star_color': '#FFFFFF', 'shading': True, 'fps': 30, 'star_density': 0.012, 'star_seed': 42}


def load_config(path):
    """Load and validate user settings, using defaults for missing keys."""
    config = DEFAULTS.copy()
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Configuration must be a JSON object")
        unknown = data.keys() - config.keys()
        if unknown:
            raise ValueError(f"Unknown settings: {', '.join(sorted(unknown))}")
        config.update(data)
    for key in ("planet_color", "inner_ring_color", "outer_ring_color", "star_color"):
        if not isinstance(config[key], str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", config[key]):
            raise ValueError(f"{key} must be a hex color, e.g. #FFFFFF")
    if type(config["shading"]) is not bool:
        raise ValueError("shading must be true or false")
    if type(config["fps"]) is not int or not 1 <= config["fps"] <= 120:
        raise ValueError("fps must be an integer between 1 and 120")
    if type(config["star_density"]) not in (int, float) or not 0 <= config["star_density"] <= 1:
        raise ValueError("star_density must be between 0 and 1")
    if type(config["star_seed"]) is not int or config["star_seed"] < 0:
        raise ValueError("star_seed must be a non-negative integer")
    return config


def rgb(hex_color):
    value = hex_color.lstrip('#')
    if len(value) != 6:
        raise ValueError(f"Expected a six-digit RGB color: {hex_color}")
    return np.array([int(value[i:i+2], 16) for i in (0, 2, 4)])


def starfield(t, w, h, config):
    rng = np.random.default_rng(config["star_seed"])
    count = int(w*h*config["star_density"])
    cells = rng.choice(w*h, count, replace=False)
    base = rng.uniform(65, 165, count)
    phase = rng.uniform(0, 2*np.pi, count)
    speed = rng.uniform(.25, 1.1, count)
    amplitude = rng.uniform(8, 35, count)
    shades = np.clip(base + amplitude*np.sin(t*speed+phase), 35, 205).astype(int)
    glyphs = rng.choice(list("...+*"), count, p=[.30,.30,.30,.08,.02])
    return cells, shades, glyphs


def render(t, w, h, config):
    y, x = np.mgrid[:h, :w].astype(float)
    scale = min(w / 5.2, h * 2 / 3.8)
    x = (x - (w-1)/2) / scale
    y = ((h-1)/2-y)*2 / scale
    tilt = 0.48 + 0.12*np.sin(t*.3)
    a = .22*np.sin(t*.25)
    u = x*np.cos(a)+y*np.sin(a)
    v = -x*np.sin(a)+y*np.cos(a)
    z = np.sqrt(np.maximum(0, 1-x*x-y*y))
    sphere = x*x+y*y <= 1
    lat = v*np.cos(tilt)+z*np.sin(tilt)
    lon = np.arctan2(u, z*np.cos(tilt)-v*np.sin(tilt))
    bands = .78+.10*np.sin(lat*35)+.06*np.sin(lat*79+ .5*np.sin(lon*4-t*.6))+.04*np.sin(lat*16+lon*3-t*.7)
    light = np.clip(-.55*x+.35*y+.76*z,0,1)
    brightness = np.where(sphere, bands*(.12+.88*light if config["shading"] else 1.0),0)
    r = np.sqrt(u*u+(v/np.sin(tilt))**2)
    rz = -v/np.tan(tilt)
    rings = (r>1.18)&(r<2.18)&~((r>1.77)&(r<1.85))&~((r>1.32)&(r<1.36))
    visible = rings & (~sphere | (rz>z))
    ringlight = (.47+.12*np.sin(r*110)+.09*np.sin(r*47))*(.8-.15*u/2.2 if config["shading"] else .8)
    brightness = np.where(visible,ringlight,brightness)
    idx = np.clip((brightness*(len(CHARS)-1)).astype(int),0,len(CHARS)-1)
    gray = np.clip(np.rint(45 + 210 * brightness**0.8), 0, 255).astype(int)
    glyph_grid = CHARS[idx].copy()
    cells, shades, glyphs = starfield(t, w, h, config)
    outside = ~(sphere | visible)
    keep = outside.ravel()[cells]
    glyph_grid.ravel()[cells[keep]] = glyphs[keep]
    gray.ravel()[cells[keep]] = shades[keep]
    palette = np.broadcast_to(rgb(config["planet_color"]), (h, w, 3)).copy()
    palette[visible & (r < 1.81)] = rgb(config["inner_ring_color"])
    palette[visible & (r >= 1.81)] = rgb(config["outer_ring_color"])
    palette.reshape(-1, 3)[cells[keep]] = rgb(config["star_color"])
    colors = np.rint(palette * (gray[..., None] / 255.0)).astype(int)
    lines = []
    for chars, shades in zip(glyph_grid, colors):
        parts = []
        previous = None
        for char, shade in zip(chars, shades):
            shade = tuple(shade)
            if char != ' ' and shade != previous:
                parts.append(f"\033[38;2;{shade[0]};{shade[1]};{shade[2]}m")
                previous = shade
            parts.append(char)
        lines.append(''.join(parts))
    return '\n'.join(lines)

def main():
    parser = argparse.ArgumentParser(description="Real-time ASCII Saturn renderer")
    parser.add_argument("--config", type=Path, default=Path(__file__).resolve().with_name("config.json"))
    args = parser.parse_args()
    try:
        config = load_config(args.config)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    start=time.monotonic()
    sys.stdout.write('\033[?1049h\033[?25l\033[37m\033[48;2;0;0;0m\033[2J')
    try:
        while True:
            tick=time.monotonic()
            w,h=shutil.get_terminal_size((100,35))
            sys.stdout.write('\033[H'+render(tick-start,max(1,w-1),max(1,h-1),config))
            sys.stdout.flush()
            time.sleep(max(0,1/config["fps"]-(time.monotonic()-tick)))
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write('\033[0m\033[?25h\033[?1049l'); sys.stdout.flush()

if __name__ == "__main__":
    main()
