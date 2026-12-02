"""Render the local ARCHIVE 001 proof to layout/ using the adjacent JSON files."""
import json
import os
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "layout"


def data(name):
    return json.loads((ROOT / f"{name}.json").read_text(encoding="utf-8"))


CONTENT = data("content")
PHOTOS = data("images")
MOTION = data("motion")
NAV = [("about", "ABOUT")]


class Page:
    def __init__(self, route, theme, description):
        self.route = route
        self.theme = theme
        self.description = description
        self.destination = SITE / route / "index.html"
        self.prefix = os.path.relpath(SITE, self.destination.parent) + "/"

    def url(self, route="", fragment=""):
        path = self.prefix + (f"{route}/" if route else "") + "index.html"
        return path + (f"#{fragment}" if fragment else "")

    def image(self, path, sizes, eager=False):
        info = PHOTOS[path]
        src = self.prefix + "media/" + quote(path)
        small = self.prefix + "media/small/" + quote(path)
        loading = "eager" if eager else "lazy"
        return (
            f'<img src="{src}" srcset="{small} {info["small_width"]}w, '
            f'{src} {info["width"]}w" sizes="{sizes}" '
            f'width="{info["width"]}" height="{info["height"]}" '
            f'alt="{escape(info["alt"])}" loading="{loading}" decoding="async">'
        )

    def photo(self, item, sizes="(max-width: 704px) 92vw, 85vw", cls="", eager=False):
        path, caption = item
        large = self.prefix + "media/" + quote(path)
        return (f'<figure class="plate {cls}"><a class="zoom" href="{large}" '
                f'aria-label="Enlarge photograph, {escape(caption)}">{self.image(path, sizes, eager)}</a>'
                f'<figcaption>{escape(caption)}</figcaption></figure>')

    def pair(self, left, right, asymmetric=False):
        cls = " gallery-offset" if asymmetric else ""
        return (f'<div class="gallery-pair{cls}">'
                f'{self.photo(left, "(max-width: 704px) 92vw, 49vw")}'
                f'{self.photo(right, "(max-width: 704px) 78vw, 39vw")}</div>')

    def sequence(self, rows):
        spreads = []
        for row in rows:
            outfit_sheet = row == "outfit_sheet"
            if outfit_sheet:
                row = CONTENT["outfit_sheet"]
            if len(row) > 2:
                plates = "".join(self.photo(item, "(max-width: 704px) 41vw, 26vw") for item in row)
                style = " outfit-proof" if outfit_sheet else ""
                anchor = ' id="outfit-sheet"' if outfit_sheet else ""
                spreads.append(f'<div class="contact-sheet{style}"{anchor}>{plates}</div>')
            elif len(row) == 2:
                spreads.append(self.pair(*row, asymmetric=True))
            elif row:
                spreads.append(self.photo(row[0], cls="inset-photo"))
        return "".join(spreads)

    def heading(self, title, eyebrow="", extra=""):
        kicker = f'<p class="eyebrow">{escape(eyebrow)}</p>' if eyebrow else ""
        return f'<header class="title-block">{kicker}<h1>{title}</h1>{extra}</header>'

    def video(self, entry, index):
        label = f"film-{index}"
        source = self.prefix + quote(entry["src"])
        poster = self.prefix + quote(entry["poster"])
        title = escape(entry["title"])
        return (
            f'<figure class="motion-film"><video controls playsinline preload="none" '
            f'width="{entry["width"]}" height="{entry["height"]}" poster="{poster}" '
            f'aria-labelledby="{label}" aria-describedby="{label}-description">'
            f'<source src="{source}" type="video/mp4">'
            f'<a href="{source}">Open the video file</a></video>'
            f'<figcaption><strong id="{label}">{title}</strong>'
            f'<p hidden id="{label}-description">{escape(entry["description"])}</p>'
            f'</figcaption></figure>'
        )

    def write(self, body):
        def nav_link(route, label, cls=""):
            is_section = route == self.route or (route == "stories" and self.route.startswith("stories/"))
            current = ' aria-current="location"' if is_section and not cls else ""
            return f'<a class="{cls}" href="{self.url(route, "index" if not route and not cls else "")}"{current}>{label}</a>'

        links = "".join(nav_link(route, label) for route, label in NAV)
        social = ""
        if self.theme == "home":
            public_url = "https://talimiya.github.io/archive-001/"
            cover = quote(CONTENT["opening"][0])
            social = f"""<meta property="og:type" content="website">
  <meta property="og:title" content="ARCHIVE 001">
  <meta property="og:description" content="Fashion and visual archive by Miya Tali.">
  <meta property="og:url" content="{public_url}">
  <meta property="og:image" content="{public_url}media/{cover}">
  <link rel="canonical" href="{public_url}">"""
        html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(self.description)}">
  {social}
  <title>ARCHIVE 001</title>
  <link rel="stylesheet" href="{self.prefix}archive.css?v=scrapbook-04">
  <script defer src="{self.prefix}viewer.js"></script>
</head>
<body class="{self.theme}">
  <a class="skip" href="#content">Skip to content</a>
  <div class="wrap">
    <header class="top">
      {nav_link("", "ARCHIVE 001", "home-link")}
      <nav aria-label="Main navigation">{links}</nav>
    </header>
    <main id="content" tabindex="-1">
      {body}
    </main>
    <footer class="end">{nav_link("", "ARCHIVE 001", "home-link")}</footer>
  </div>
</body>
</html>
"""
        self.destination.parent.mkdir(parents=True, exist_ok=True)
        self.destination.write_text(html, encoding="utf-8")


def homepage():
    page = Page("", "home", "ARCHIVE 001, a personal creative archive by Miya Tali. Photographs, editorials, garments and visual studies.")
    opening = page.photo(CONTENT["opening"], "(max-width: 704px) 53vw, 26vw", "lead-print", eager=True)
    inset = page.photo(CONTENT["cover_inset"], "(max-width: 704px) 26vw, 13vw", "small-print", eager=True)
    spreads = []
    for treatment, items in CONTENT["scrapbook"]:
        plates = []
        for number, (path, caption) in enumerate(items, 1):
            if treatment == "four-prints":
                caption = f"{number:02} / {caption}"
            sizes = "(max-width: 704px) 85vw, 40vw"
            plates.append(page.photo([path, caption], sizes))
        anchor = ' id="outfit-sheet"' if treatment == "outfit-proof" else ""
        spreads.append(f'<div class="spread {treatment}"{anchor}>{"".join(plates)}</div>')
    rows = "".join(spreads)
    films = "".join(page.video(film, i) for i, film in enumerate(MOTION))
    page.write(f"""<header class="zine-cover">
<h1><a href="{page.url()}" aria-label="ARCHIVE 001"><img class="masthead" src="./assets/archive-ink.svg?v=burnt-orange-03" width="1112" height="277" alt="ARCHIVE"><span class="issue">001</span></a></h1>
<p class="maker">Created by Miya Tali</p>
{opening}{inset}
</header>
<section id="index" aria-label="Photographic archive">
<div class="gallery scrapbook">{rows}</div>
<div class="motion-grid" aria-label="Motion">{films}</div>
</section>""")


def stories():
    page = Page("stories", "", "Photographic stories and editorial sequences in ARCHIVE 001.")
    listings = []
    for story in CONTENT["stories"]:
        if not story["rows"]:
            continue
        route = "stories/" + story["slug"]
        title, label, credit = (escape(story[key]) for key in ("title", "label", "credit"))
        cover = story["rows"][0][0]
        listings.append(f"""<a class="story-entry" href="{page.url(route)}">
{page.image(cover[0], "(max-width: 640px) 88vw, 35vw", True)}
<div><span class="eyebrow">{label}</span><h2>{title}</h2><p>{credit}</p></div></a>""")
        article = Page(route, "article", f'{story["title"]}. {story["label"]} in ARCHIVE 001.')
        notes = "".join(f"<dt>{escape(role)}</dt><dd>{escape(value)}</dd>"
                        for role, value in story.get("credits", {}).items() if value)
        credits = f'<dl>{notes}</dl>' if notes else ""
        description = escape(story.get("description", ""))
        first, *rest = story["rows"]
        cover_row = (article.photo(first[0], "(max-width: 640px) 93vw, 40vw", "cover", True)
                     + article.sequence([[item] for item in first[1:]]))
        article.write(f"""{article.heading(title, label)}
<p class="byline">{credit}</p><div class="story-copy">{description}{credits}</div>
<div class="gallery">{cover_row}{article.sequence(rest)}</div>
<a class="read-link" href="{article.url("stories")}">Stories</a>""")
    page.write(page.heading("Stories") + "".join(listings))


def about():
    page = Page("about", "about", "About Miya Tali, fashion stylist and creator of Destroy Dat Denim.")
    links = "".join(f'<p><a href="{escape(m["href"])}">{escape(m["label"])}</a></p>' for m in CONTENT["contact_methods"])
    page.write(f"""<div class="profile"><div>{page.heading('Miya Tali', 'About')}
<p class="intro">{escape(CONTENT["about"])}</p>
{links}</div>
{page.photo(CONTENT["about_image"], "(max-width: 640px) 88vw, 42vw", eager=True)}</div>""")


def contact():
    page = Page("contact", "", "Inquiries for Miya Tali, including styling, garments and collaborations.")
    links = "".join(f'<p><a href="{escape(m["href"])}">{escape(m["label"])}</a></p>'
                    for m in CONTENT["contact_methods"])
    page.write(f"""{page.heading('Contact', 'Miya Tali')}
<div class="contact-methods">{links or '<p>Details pending.</p>'}</div>""")


def legacy_links():
    aliases = {"miya-tali": ("about", ""), "miya-tali/garden-preview": ("", "index"),
               "destroy-dat-denim": ("", "index"), "destroy-dat-denim/archive-001": ("stories/archive-001", "")}
    aliases.update({"review": ("", ""), "contact": ("about", ""), "stories": ("", "index"),
                    "stories/archive-001": ("", "index"), "destroy-dat-denim/archive-001": ("", "index")})
    for old, (new, fragment) in aliases.items():
        page = Page(old, "", "")
        url = page.url(new, fragment)
        page.destination.parent.mkdir(parents=True, exist_ok=True)
        page.destination.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8">'
                                    f'<meta http-equiv="refresh" content="0;url={url}">'
                                    f'<title>ARCHIVE 001</title><a href="{url}">Continue to ARCHIVE 001</a></html>',
                                    encoding="utf-8")


if __name__ == "__main__":
    homepage()
    about()
    legacy_links()
