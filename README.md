# ARCHIVE 001

ARCHIVE 001 is Miya Tali’s fashion and visual archive, featuring styling, editorials and Destroy Dat Denim.

The static pages live in `layout/`. The public repository contains the HTML, CSS, JavaScript and Python builder. The full local copy includes the display photographs, videos, fonts and scanned frame assets referenced by the site.

## Local preview

With the display files in `layout/`, run:

```sh
python3 build.py
python3 -m http.server 8101 --bind 127.0.0.1 --directory layout
```

Open [the local preview](http://127.0.0.1:8101/).

Edit `content.json` to change the order of the scrapbook spreads, captions and About copy. Image dimensions and alt text are in `images.json`. Video entries are in `motion.json`. Run the builder after editing these files.
