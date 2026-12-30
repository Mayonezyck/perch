# Perch 0.2.0 · Desktop playtest

Perch is a small floating birdwatching game. You can collect simulated sightings from a catalog of 600 species. The game runs locally without a Perch login. Pick the file for your desktop.

## Windows 11 · x64

Run **Perch-Windows.exe** and select **Install**. The installer includes the game runtime, installs for the current Windows user and adds Perch to Start. You can open it immediately from the last installer screen.

This is an unsigned preview. Windows may display a publisher warning. The installer and offline play were tested under Wine on Linux. Native Windows location permission, transparency and scaling still need feedback from Windows testers.

To remove the app, quit Perch and use Windows Settings → Apps → Installed apps → Perch. The journal stays in `%LOCALAPPDATA%\Perch`.

## Linux · Ubuntu 24.04 or compatible desktop

Save **Perch-Linux.sh**. Open a terminal in the download folder and run

```sh
sh Perch-Linux.sh
```

The script opens the game from a temporary folder. Keep the file for future launches. To try it with a disposable journal, run `sh Perch-Linux.sh --guest`. Your regular journal lives in `$XDG_DATA_HOME/perch-widget`, usually `~/.local/share/perch-widget`.

Use system Python 3.10 or newer, Pillow 9.1 or newer, PyGObject and GTK 3. On Ubuntu 24.04, missing dependencies can be installed with

```sh
sudo apt install python3 python3-gi python3-pil gir1.2-gtk-3.0 gir1.2-pango-1.0 tzdata ca-certificates
```

Run the game as your normal desktop user. A compositing desktop works best. Window placement and always-on-top behavior can vary on Wayland.

## Your first sighting

1. Select **Practice offline**. You'll see a simulated Rochester morning and a bird that stays for 45 seconds.
2. Click the bird to log it. Drag the artwork to move it. Right-click to open **Watch**. Open **Life list** to see your entry.
3. Choose a city or allow location access for a live watch. Use **Change habitat** to see nearby habitats. Night, storms and quiet periods can leave a habitat empty.
4. Log 10 different species in live watches to unlock the shelter. Practice sightings stay separate.
5. Right-click the widget, open the gear menu and choose **Quit Perch**. Launch again to resume your journal.

## Location and privacy

Offline practice makes no external requests. Live play sends the selected city center or an approximate map cell to OpenStreetMap, iNaturalist and Open-Meteo. Those services receive ordinary request information such as your IP address. Perch stores its journal and caches locally. If location access is unavailable, choose a city manually. Choose offline practice or quit to stop future live requests.

## Feedback

Please include your operating system, display scale, what you clicked, what happened and what you expected. Especially useful checks include dragging across displays, declining location, changing cities, and reopening the life list. Crop out private information from screenshots. Keep your journal and location data private.
