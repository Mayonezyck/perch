# Perch

A tiny birdwatching game that floats on your desktop. Leave it in the corner while you work. When a bird lands, click it before it flies away to add it to your life list.

![A feeder, a pond, a woodland branch and a shoreline in Perch](docs/habitats.gif)

## Download the 0.2.0 playtest

| Desktop | Download | Getting started |
| --- | --- | --- |
| Windows 11, x64 | [Perch-Windows.exe](https://github.com/Mayonezyck/perch/releases/download/v0.2.0/Perch-Windows.exe) | Run the installer, then open Perch from Start. |
| Linux | [Perch-Linux.sh](https://github.com/Mayonezyck/perch/releases/download/v0.2.0/Perch-Linux.sh) | Open a terminal in your download folder and run `sh Perch-Linux.sh`. |

The Windows installer is unsigned and has been tested under Wine. Feedback from native Windows desktops is welcome. Linux was tested on Ubuntu 24.04 with GNOME on X11 and needs Python, GTK 3, PyGObject and Pillow. See the [playtest guide](docs/PLAYTEST.md) for dependencies, setup and removal.

[Release notes](https://github.com/Mayonezyck/perch/releases/tag/v0.2.0) · [SHA-256 checksums](docs/SHA256SUMS.txt) · [Report a problem](https://github.com/Mayonezyck/perch/issues)

## Catch your first visitor

Choose **Practice offline** for a morning in Rochester, New York. The first bird stays for 45 seconds. Click the bird to log it, drag the artwork to move the widget, and right-click to open **Watch**. The gear menu lets you change size or quit.

For a live watch, pick a city or allow approximate location. Keep an eye on local time. A feeder might stay quiet for several minutes, and most songbirds sleep through the night.

- **Travel with your journal.** Collect birds from a catalog of 600 species. The life list tracks first sightings across cities.
- **Watch nearby habitats.** Map features within 30 km determine whether you can visit a backyard, pond, woodland, meadow, shore or open ocean.
- **Try different food.** Sunflower, nyjer, suet and mealworms favor different birds. Refilling the feeder briefly disturbs it.
- **Watch the weather.** Wind, rain and local daylight change the odds of a visit. Log 10 different species in live play to unlock shelter for the backyard and woods.

![Six pixel-art birds from the regional catalog](docs/us-birds.gif)

## How it works

Perch simulates encounters using historical sightings for the current month. It runs a local server on your computer, requires no Perch account and keeps your journal on the device. It never submits sightings to a wildlife database.

Live play sends the chosen city center or a rounded map cell to [iNaturalist](https://www.inaturalist.org/), [OpenStreetMap](https://www.openstreetmap.org/copyright) via Overpass, and [Open-Meteo](https://open-meteo.com/). Practice works offline. The [field guide](docs/GUIDE.md) covers location privacy, data credits, weather, progression, and the local API. The [US coverage report](docs/coverage.md) lists sampled locations and months.

## Run from source

On Ubuntu 24.04, run these commands in the repository root.

```sh
sudo apt install python3 python3-gi python3-pil gir1.2-gtk-3.0 gir1.2-pango-1.0 tzdata ca-certificates
/usr/bin/python3 -B -m src
```

Run the offline tests with `/usr/bin/python3 -B -m unittest discover -v`. For installer builds, see [packaging](packaging/README.md).

## Repository layout

| Folder | Contents |
| --- | --- |
| [src/simulation](src/simulation/) | Species traits, habitat rules, daylight and encounter timing |
| [src/rendering](src/rendering/) | Bird sprites, scenery and weather effects |
| [src/services](src/services/) | Desktop location, cities, weather, local server and client |
| [src/ui](src/ui/) | Floating widget, controls and pointer handling |
| [assets](assets/) | Desktop icon and widget styles |
| [data](data/) | Bundled city atlas, land mask, regional species and Rochester samples |
| [tests](tests/) | Offline regression tests |
| [docs](docs/) | Player guides, coverage report, previews and release checksums |
| [packaging](packaging/) | Windows and Linux build scripts |
