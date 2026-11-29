#!/usr/bin/env python3
"""Launch ASCII Orbit on a selected Hyprland output."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def monitors():
    result = subprocess.run(['hyprctl', '-j', 'monitors'], check=True, capture_output=True, text=True)
    return [m for m in json.loads(result.stdout) if not m.get('disabled', False)]


def command(output, config=None):
    args = ['kitten', 'panel', '--edge=center', '--layer=bottom', f'--output-name={output}', '--override=background=#000000', '--override=background_opacity=1.0', '--override=window_padding_width=0', '--override=font_size=10', sys.executable, str(Path(__file__).resolve().with_name('ascii_orbit.py'))]
    if config is not None:
        args += ['--config', str(Path(config).expanduser().resolve())]
    return args


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--monitor', help='Output name, e.g. HDMI-A-1')
    group.add_argument('--list', action='store_true', help='List active outputs and exit')
    parser.add_argument('--config', help='Alternative renderer configuration')
    args = parser.parse_args()
    try:
        outputs = monitors()
        if not outputs:
            raise ValueError('No active monitors found')
        names = [m['name'] for m in outputs]
        if args.list or not args.monitor:
            for i, m in enumerate(outputs, 1):
                print(f"{i}. {m['name']} — {m.get('description', '')}")
        if args.list:
            return 0
        if args.monitor:
            output = args.monitor
            if output not in names:
                raise ValueError(f'Unknown output {output!r}; available: {", ".join(names)}')
        elif len(names) == 1:
            output = names[0]
        else:
            if not sys.stdin.isatty():
                raise ValueError('Use --monitor for non-interactive startup')
            choice = int(input('Select monitor number: '))
            if not 1 <= choice <= len(names):
                raise ValueError('Invalid monitor number')
            output = names[choice - 1]
        if not shutil.which('kitten'):
            raise ValueError('Kitty kitten executable not found')
        cmd = command(output, args.config)
        os.execvp(cmd[0], cmd)
    except (OSError, ValueError, subprocess.CalledProcessError, EOFError) as exc:
        print(f'ASCII Orbit: {exc}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == '__main__':
    sys.exit(main())
