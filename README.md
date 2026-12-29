This repository is the source for [loganmann.com](https://loganmann.com), a site showcasing Logan Mann's travel photography: a full-screen slideshow of his photos on tonal mats, trip cards, and a link to the TripLog map project at `/triplog/`.

## View locally

Run this command from the repository root:

```powershell
python -m http.server 8000
```

Then open http://localhost:8000/.

The map is in the separate [triplog](https://github.com/loganmmann/triplog) repository and is served at `/triplog/`. To also view the map locally, copy the TripLog repository's `web-shaded` folder, including its generated `data/` files, to a folder named `triplog` at the root of this website repository. Git ignores that local `triplog/` folder.

## Tests

The tests need Python 3.12, [uv](https://docs.astral.sh/uv/getting-started/installation/), and Node.js.

```powershell
uv sync
uv run pytest
```

## Files

- `index.html`, `home.css`, and `js/`: the home page
- `cover/`: the slideshow and its photos
- `trips/`: the trip cards and their photos
- `docs/home-page-notes.md`: details about the page
- `tests/`: tests for the home page
