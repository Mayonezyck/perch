# Perch

![Four Perch habitats at desktop scale](habitats.gif)

See the [playtest guide](PLAYTEST.md) for installation and troubleshooting. To launch from source on Linux, run `/usr/bin/python3 -B -m src` from the repository root. Starting Perch again reopens the controls.

## First watch

- **Allow while using Perch** requests city-level location. Your desktop may accept the request without opening another prompt. Perch can follow your city while open and remembers this choice on restart. If the desktop grants permission but sends no location within 15 seconds, select a city or retry.
- **Use Rochester, NY** and **Choose another city** work even when desktop location services are off. Both use live bird and weather data. Choose another city whenever you move.
- **Practice offline** uses a Rochester morning with a bundled seasonal bird list, no weather request, and a separate practice journal. Your first practice visitor stays for 45 seconds.

The cardinal during setup is a preview. A live feeder can stay quiet for several minutes or overnight. Hover over the tray for its status. Click a bird before it leaves to log one simulated sighting. A second click opens its entry. Each species counts once on the life list and once in each city where you log it. Both manual and automatic locations contribute. The game does not certify travel or submit observations to a wildlife database.

**Drag** the artwork to move it. **Right-click** anywhere on it or click the habitat below the bird. Open **Watch**, then **Change habitat** under the scene name. Select a habitat to watch it immediately. The food row appears only in the backyard. The location name opens the travel controls. The gear controls size, sharing and quitting. Escape hides the panel.

## Local birds

Perch has **600 species worldwide**. In **Watch**, open **Local birds** to see records for this habitat within 30 km during the current calendar month. Each count combines reports from multiple years. A species with many reports is easier to find in the list, but may still be hard to observe. A feeder hint gives one food the bird accepts in the game. Birds with no hint may pass through without feeding.

**New** shows birds you have yet to log on any live watch. **Logged** shows matches with your life list across cities. Practice uses its own history. Hover over a name to see the scientific name. The list is a guide, and only clicking a visitor in the floating widget counts as a sighting.

![Western Meadowlark, Bald Eagle, Roseate Spoonbill, Gambel’s Quail, ʻIʻiwi and Atlantic Puffin](us-birds.gif)

The [US coverage check](coverage.md) compares seasonal samples from all 50 states, Washington, DC and additional areas. Local records still decide availability. Some remote locations have few reports or none at all.

## Where you can watch

Each watch checks a **30 km radius**. Perch remembers one selection per location and keeps separate visit timers for each habitat. A different location can have different options. The numbers in the picker count supported species with local records for this calendar month across years. The same bird can occur in more than one habitat.

| Habitat | Nearby map evidence | Examples |
| --- | --- | --- |
| Backyard | A mapped residential area or settlement | Cardinals, finches, chickadees |
| Pond | A pond, lake, reservoir, oxbow, lagoon or other mapped standing water | Swans, ducks, geese |
| Woodland | A mapped wood or forest | Woodpeckers, hawks and nocturnal owls |
| Shoreline | A coastline or beach, including lakeside beaches | Sandpipers, gulls, herons |
| Open country | Mapped meadow, farmland, scrub, grassland, heath, tundra or desert | Meadowlarks, sparrows, quail and kestrels |
| Open ocean | No mapped local habitats and no nearby land in the land grid | Gulls and albatrosses where recorded |

Habitat data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/). A single [Overpass radius query](https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL#Relative_to_other_elements_\(around\)) returns feature counts. The bundled Rochester counts use the same query at 43.15° N, 77.62° W. Land coverage comes from public-domain [Natural Earth 1:10m land polygons](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/), rasterized onto a 0.05° grid without the Null Island reference marker. Small islands, untagged features, large polygons enclosing the entire search area and ambiguous water tags can produce errors. The checks approximate habitat, not water quality or access rights.

Empty inland searches show a compass. When the map is offline, Perch tries saved coverage, the Rochester sample, or the city atlas for a named backyard. It never unlocks a pond from bird reports alone. Open ocean can be completely quiet if no local species match. To see the remote-location behavior, choose another city and enter `0, -140` for the Pacific, or `24, 15` for the Sahara. This changes the selected watch until you choose another location.

## What decides a visit?

For each city and local calendar month, the server checks the top 200 bird taxa by [iNaturalist research-grade observations](https://help.inaturalist.org/en/support/solutions/articles/151000169936-what-is-the-data-quality-assessment-and-how-do-observations-qualify-to-become-research-grade-) within 30 km across years. It matches scientific names against 600 illustrated species, filtered by habitat. Coverage is strongest in North America. A species outside this shortlist cannot visit. If no local records match, Perch keeps the tray quiet.

Visits favor the morning and late afternoon. The model allows a short twilight window. In darkness, only locally reported nocturnal owls can visit the woodland. Several owls, including Snowy and Burrowing Owls, use the daytime pool in this model.

The visit model discounts isolated reports and compresses high counts. Only the backyard uses food. Food preferences draw on [Project FeederWatch](https://feederwatch.org/learn/feeding-birds/food-types/). Matching food increases a species' relative selection weight by 22%. Each feeding uses one of 24 portions. Other visitors can perch without eating. After 24 hours the food expires. Changing or refilling it disturbs the feeder for at least 90 seconds. Polling faster cannot reroll a visitor. No sightings accrue while the app is closed.

These are game parameters. Reports reflect uneven observer effort, so visit probabilities are not measured abundance or actual live detections. Sprites emphasize representative field marks and simplify plumage, sex and age. Several species use the same body shape, with individual markings or proportions. For field identification see [Cornell Lab’s All About Birds](https://www.allaboutbirds.org/guide/) and the [Hawaiʻi State Parks guide](https://dlnr.hawaii.gov/dsp/wildlife/birds/).

## Weather and shelter

Click the **time and temperature** in **Watch** for the current location's weather, reading time, wind, cloud cover, precipitation and daylight. The **Show weather on widget** switch hides the visual effects. Weather still affects visits and the shelter still works. Try the animated samples in the panel at any time. Preview birds cannot be logged.

![Weather previews showing a sheltered cardinal, a swan in rain, an owl in snow and a heron in fog](weather.gif)

**Log 10 different species on live watches** to earn a permanent shelter. The **Life list** shows progress. Existing sightings count across all cities and habitats, including both manual and location-sharing modes. Repeats and offline practice birds do not count.

- The roof opens automatically in **backyards and woods** during precipitation, winds of at least 28 km/h or gusts of at least 45 km/h. It retracts in fair weather. Ponds, shorelines and the open ocean remain exposed.
- Rain, strong wind and fog reduce ordinary visits. Cover eases the rain and wind penalties and attracts birds even when the tray is empty. Normal species, daylight and refill rules still apply.
- Thunderstorms, sustained wind of at least 60 km/h or gusts of at least 85 km/h stop exposed visits. Under the roof, nearby birds can still arrive at 15% of the baseline activity for that time of day. These are game parameters, not wildlife predictions.
- New journal entries remember the conditions at the time of logging and whether the bird was under cover.

[Open-Meteo](https://open-meteo.com/en/docs) provides modeled weather for the same city center or rounded location used by the watch. All habitats at that location share one reading. It is a local estimate and cannot resolve the microclimate at a particular pond or feeder. Perch animates wind, precipitation, fog and cloud cover, with changing light around dawn and dusk. The crescent marks a clear night and does not track the lunar phase. If fresh weather is unavailable, Perch labels saved readings, drops them at two hours of age and estimates daylight from latitude and date. It never fills a missing reading from another location. Open-Meteo data is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Location and storage

Before an initial choice, Perch makes no location or bird requests. Selecting a named city uses its atlas center. Windows uses its location service. On Linux, the [desktop location portal](https://flatpak.github.io/xdg-desktop-portal/docs/doc-org.freedesktop.portal.Location.html) supplies approximate positions. The widget rounds fixes and typed coordinate pairs to 0.05° cells. A full step is about 5.6 km north to south. The 30 km search uses the cell center, so borderline features can differ from those around your precise position. Small movements are ignored to reduce drift. A nearby town can label the journal, but it does not move this search to town. Remote areas use a grid label and approximate longitude-based time zone.

The local server receives a city or grid identifier, a random local station token, the habitat and any feeder choices. Live mode queries OpenStreetMap via Overpass, iNaturalist and Open-Meteo using the city center or the rounded cell. Providers receive ordinary request information such as IP address. Perch stores coarse location identifiers locally for caches, timers and journal history. It does not save the raw device fix. Offline practice sends no outside requests.

Choose a city to stop following. Choose offline practice or quit to stop future external requests. Changing mode preserves the journal. On Windows, your journal and settings live in `%LOCALAPPDATA%\Perch`. On Linux, settings, station state and cached responses stay under `$XDG_DATA_HOME/perch-widget`, normally `~/.local/share/perch-widget`. Back up that folder with Perch closed. For an isolated session, set `PERCH_DATA` to another directory. Maps refresh weekly, weather about every 15 minutes and bird records daily. Saved habitat counts can be used for up to six weeks if the map service is unavailable. If a service fails, cached data may be used for up to two hours or six days for weather and bird records respectively. Rochester also has a bundled fallback.

The atlas is a compressed, reduced [GeoNames cities15000](https://www.geonames.org/export/) extract under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Some smaller places and suburbs are omitted. Rochester's offline counts are aggregated from the [iNaturalist API](https://api.inaturalist.org/v1/docs/) by month at 43.16° N, 77.61° W, rounded slightly differently from the live GeoNames center. Thanks to iNaturalist observers and identifiers. All sprites are drawn in code.

## Local API and tests

By default the launcher starts an HTTP server on a free loopback port inside the app and shuts it down on quit. No cloud endpoint is deployed. To run the same service and widget as separate processes, use these commands in two terminals from the repository root.

```sh
/usr/bin/python3 -B -m src.services.server --port 48731
/usr/bin/python3 -B -m src --port 48731
```

`GET /health` checks the service. `POST /v1/watch` takes JSON, a 32-character lowercase hexadecimal `X-Perch-Session` header and a GeoNames city ID. This example requires no external connection.

```json
{"city":5134086,"offline":true,"habitat":"pond"}
```

Omit `offline` for live conditions. The server validates `habitat` against the map. Choices are `yard`, `pond`, `woods`, `shore`, `field` and `sea`. The response gives the active `habitat` and a `habitats` object containing the available sites with their species counts. The `catalog` field gives the global total. The `local` object maps supported scientific names to nearby report counts in the active habitat before light and weather filters. For coordinate watches the client sends an additional `grid` pair of integer latitude and longitude indices in twentieths of a degree. The server validates it against the city or remote area ID. Include `offer` only for a deliberate refill or change. Valid values are `s` for sunflower, `n` for nyjer, `t` for suet, `m` for mealworms and `-` for clearing. The response includes `status`, `poll` in seconds, conditions, feeder state and either a timed `visit` or null. The `weather` object gives temperature in °C, wind and gusts in km/h, incoming direction in degrees, cloud cover in percent and a Unix timestamp. For compatibility, `rain` is the total liquid-equivalent precipitation in mm per 15 minutes. `liquid` gives rain plus showers in mm and `snow` is snowfall in cm over the same interval. `weather_status` distinguishes current, cached, unavailable and offline data. `sky` describes the scene and `shelter` reports distinct species, goal, unlock and active state. The server checks the local journal for the matching session. Keep the server and widget on the same data directory.

The server is for local use. The session token separates stations and does not authenticate users for public hosting.

Tested on Ubuntu 24.04, GNOME X11, using the system Python, GTK 3, PyGObject, Pillow and system time zones. Other window managers, especially Wayland compositors, may limit positioning or always-on-top behavior. Run offline tests from the repository root with `/usr/bin/python3 -B -m unittest discover -v`.
