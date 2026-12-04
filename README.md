# orbit-fetch

A random pixel planet next to your system info every time you open kitty. It's made to go with [Retro Orbit](https://github.com/DamienR1/retro-orbit), and it replaces the Pokémon from KoolDots' `pokemon-colorscripts | fastfetch` greeting.

![The planets](preview.png)

18 in all. Planets: Earth, Saturn, lava, ice, moon, a violet ringed giant, Neptune, desert, a toxic ringed world and Venus. Space: the sun, the solar system, an asteroid field, a black hole, a comet, a galaxy, a rocket and a satellite.

## Install

```bash
curl -fsSL https://raw.githubusercontent.com/DamienR1/orbit-fetch/main/setup.sh | bash
```

You need `fastfetch` installed (`sudo pacman -S fastfetch`). Run the same command again to update.

The installer:

- puts `orbit-fetch` in `~/.local/bin` and the images in `~/.local/share/orbit-fetch/`
- comments out the old greeting in `~/.zshrc` (and `~/.bashrc`): the `pokemon-colorscripts …` line, or a plain `fastfetch …` line. It backs the file up first.
- adds one line at the end of the file that runs `orbit-fetch`

## Use

```bash
orbit-fetch            # random planet
orbit-fetch saturn     # pick one
orbit-fetch --list     # see the names
```

Next to the picture it shows two sections. SYSTEM has OS, Hostname, Uptime and OS Age (the install date). HARDWARE has Machine (motherboard), CPU, GPU, every mounted disk and, on laptops, a battery bar. A line and the color squares go underneath. To change that list, edit `~/.local/share/orbit-fetch/fastfetch.jsonc`. To use a fastfetch config of your own, set `ORBIT_FETCH_CONFIG`.

If you use Retro Orbit, the colors come from your current theme, so they change when you run `retro-theme`. Without Retro Orbit, it uses the "orbit" colors.

Outside kitty, orbit-fetch runs plain fastfetch with its normal logo.

## Settings

Set any of these in `~/.zshrc` above the orbit-fetch line:

| Variable | Default | What it does |
|---|---|---|
| `ORBIT_FETCH_HEIGHT` | `14` | Planet height in terminal rows |
| `ORBIT_FETCH_MAXW` | `44` | The widest a picture can get, in columns (affects the ringed planets and the solar system) |
| `ORBIT_FETCH_CELL` | `2.1` | Your font's cell height ÷ width. Raise it if planets look squashed, lower it if they look stretched. |
| `ORBIT_FETCH_ONLY` | all | Only pick from these, e.g. `"earth saturn sun"` |
| `ORBIT_FETCH_CONFIG` | — | Use your own fastfetch config instead (shows whatever that config lists) |

For example: `export ORBIT_FETCH_ONLY="saturn violet neptune solar-system"`

## Add your own

Put any PNG in `~/.local/share/orbit-fetch/planets/` and it joins the rotation. For pixel art, enlarge it first with nearest-neighbour scaling (8–10×) so kitty keeps the pixels sharp.

`tools/generate.py` redraws the built-in set (it needs `python-numpy` and `python-pillow`).

## Uninstall

```bash
bash ~/.local/share/orbit-fetch-src/uninstall.sh
```

This removes orbit-fetch and uncomments your old greeting.
