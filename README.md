# ASCII Orbit

**No video loops. Just math.**

![ASCII Orbit live preview](assets/preview.gif)

A real-time ASCII Saturn renderer with procedural cloud bands, rings, RGB colors and a twinkling starfield. Runs in a true-color terminal and can be used as a live wallpaper with Kitty on Hyprland.

## Installation

Requires Python 3.10+ and NumPy. On Arch Linux / CachyOS:

```sh
sudo pacman -S python-numpy kitty
python ascii_orbit.py
```

Alternatively, in a virtual environment:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python ascii_orbit.py
```

Press Ctrl+C to exit the terminal animation.

## Configuration

Edit `config.json` and restart the renderer. Missing keys use defaults. An alternative file can be selected with `python ascii_orbit.py --config config.local.json`.

| Setting | Meaning |
| --- | --- |
| planet_color | Planet RGB hex color |
| inner_ring_color | Inner ring RGB hex color |
| outer_ring_color | Outer ring RGB hex color |
| star_color | Star RGB hex color |
| shading | Enable directional shading (true/false); texture remains |
| fps | Target frames per second (1–120) |
| star_density | Fraction of terminal cells used for stars (0–1) |
| star_seed | Non-negative integer controlling repeatable star distribution |

## Hyprland live wallpaper

Requires Hyprland and a Kitty version supporting `kitten panel --edge=center --layer=bottom`.

```sh
python wallpaper.py             # Interactive monitor selection
python wallpaper.py --list      # List active monitors
python wallpaper.py --monitor HDMI-A-1  # Select an output directly (example)
```

A single active monitor is selected automatically. For autostart, use an explicit output name from `--list` and an absolute launcher path:

```lua
hl.exec_cmd("python /absolute/path/to/ascii-orbit/wallpaper.py --monitor HDMI-A-1")
```

Replace the example output and path with your own. The launcher uses the current Python interpreter, including virtual environments, and accepts `--config` for an alternative renderer configuration. The bottom layer avoids conflicts with background-layer wallpapers. Stop the panel using its process ID. The launcher currently targets Hyprland only; terminal mode does not require Hyprland.

## Status

The original renderer and Kitty wallpaper approach have been tested on CachyOS with Hyprland. Other compositors and platforms have not been verified. This packaged revision needs a live desktop test before release.

## Development

Run `python -m unittest discover -s tests` from the project directory.
