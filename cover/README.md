# Cover slides

The full-screen cover on the home page shows the photos listed in `slides.json`, in that order. To change a slide, edit the list and put the photo in `photos/`.

```json
{"photo": "deathvalley-cave.jpg", "location": "Death Valley, California", "mat": "#2e201d"}
```

- `photo` (required): the file name in `photos/`.
- `location` (required): the small-caps label at the bottom left.
- `mat` (optional): the background color around the photo, as a hex color such as `"#2e201d"`. Pick a deep tone from the photo. The default is `"#000000"`.

The whole photo always shows, centered on its mat. The window never crops it.

A single slide shows with no arrows or dots. `tests/test_home_cover.py` checks the file and the photos.
