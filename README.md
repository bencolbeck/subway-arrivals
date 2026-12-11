# subway-arrivals

A DIY MTA subway arrival sign for a Raspberry Pi Zero 2 W with headers, connected with an RGB Matrix Bonnet, driving two chained
64x32 HUB75 panels (128x32).

Iteration done against **RGBMatrixEmulator** (renders in the
browser), then deployed to the Pi, swapping the matrix
import for `rpi-rgb-led-matrix`.

## Setup

```powershell
conda env create -f env.yml
conda activate subway-arrivals
```

`rpi-rgb-led-matrix` is deliberately *not* in `env.yml` -- it is a Linux/GPIO C
extension that only installs on the Pi. The emulator stands in for it locally.

## First check: live arrivals in the terminal

```powershell
python scripts/next_trains.py
```

Reads `settings.json`, resolves the platform, and prints the next trains. No
display hardware involved. Expect a sparse board late at night.

## Configuration

`settings.json` is the live config shared by both services (and later edited by
the phone page). It references a station by key from `stations.json`:

- `station` -- key into `stations.json` (default `franklin-av-ac`)
- `lines` -- routes to show, e.g. `["A", "C"]`
- `direction` -- `N` or `S`. At Franklin Av, **`N` is Manhattan-bound**.
- `cycle_directions` -- when `true`, alternate N/S every `cycle_interval_seconds`
  (planned for the display service; starts `false` = Manhattan-bound only)
- `mode`, `max_trains`, `brightness`, `walk_time_minutes`, `sleep` -- see scope

### Known stations (`stations.json`)

| Key | Station | Routes | Parent | Note |
| --- | --- | --- | --- | --- |
| `franklin-av-ac` | Franklin Av | A/C | A45 | Default; N = Manhattan-bound |
| `kingston-throop-avs` | Kingston-Throop Avs | A/C | A47 | |
| `bedford-nostrand-avs` | Bedford-Nostrand Avs | G | G33 | |
| `nostrand-av-ac` | Nostrand Av | A/C | A46 | |

Find more stop IDs:

```powershell
python scripts/find_station.py "utica av"
```

## Layout

- `subway_sign/` -- the package (`config`, `stations`, `feed`; renderer + web later)
- `scripts/` -- runnable utilities (`next_trains`, `find_station`)
- `settings.json` / `stations.json` -- config and the station reference

## Roadmap

1. Scaffold + live arrivals in the terminal  <- **here**
2. Renderer on the emulator (Large / Compact layouts, route bullets)
3. Display service (fetch thread + draw loop, last-good data, stale marker)
4. Flask phone control page
5. Pi deploy (real matrix lib, systemd, audio off + isolcpus, GPIO button)
