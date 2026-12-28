"""Builds the Claria website. Run: python build.py <folder with the release files>

The pages are written next to this file, which GitHub Pages serves as they are.
"""
import hashlib
import html
import sys
from pathlib import Path

from content import LANGUAGES

ROOT = Path(__file__).parent
REPO = 'getclaria/getclaria.github.io'
CONTACT = 'askclaria@gmail.com'
VERSION = '1.0.0'
# File name in the release folder, and the stable name people download.
FILES = {'windows': (f'Claria-Setup-{VERSION}.exe', 'Claria-Setup.exe'),
         'linux': (f'claria_{VERSION}_amd64.deb', 'claria_amd64.deb'),
         'android': (f'Claria-{VERSION}.apk', 'Claria.apk')}
# Platforms offered for download. Others are shown as coming soon.
PUBLISHED = ['windows', 'linux', 'android']


def release_info(folder):
    info = {}
    for key in PUBLISHED:
        source, name = FILES[key]
        data = (folder / source).read_bytes()
        info[key] = {'name': name, 'size': f'{len(data) / 2**20:.0f} MB', 'sha256': hashlib.sha256(data).hexdigest(),
                     'url': f'https://github.com/{REPO}/releases/latest/download/{name}'}
    return info


def layout(lang, page, title, body):
    t = LANGUAGES[lang]
    home = t['path']
    pages = {'': t['nav_home'], 'guide/': t['nav_guide'], 'privacy/': t['nav_privacy']}
    nav = ''.join(f'<a href="{home}{p}"{" aria-current=\"page\"" if p == page else ""}>{label}</a>'
                  for p, label in pages.items())
    switch = ''.join(
        f'<a href="{other["path"]}{page}" hreflang="{code}" lang="{code}"{" aria-current=\"true\"" if code == lang else ""}>'
        f'{other["language_name"]}</a>' for code, other in LANGUAGES.items())
    alternates = ''.join(f'<link rel="alternate" hreflang="{code}" href="https://getclaria.github.io{other["path"]}{page}">'
                         for code, other in LANGUAGES.items())
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(t['description'])}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(t['description'])}">
<meta property="og:image" content="https://getclaria.github.io/img/win-en.jpg">
<link rel="icon" href="/img/claria.png">
{alternates}
<link rel="stylesheet" href="/style.css">
<script src="/site.js" defer></script>
</head>
<body>
<a class="skip" href="#content">{t['skip']}</a>
<header class="site-header">
  <a class="brand" href="{home}"><img src="/img/claria.png" alt="" width="32" height="32">Claria</a>
  <nav aria-label="{t['nav_label']}">{nav}</nav>
  <nav class="languages" aria-label="{t['language_label']}">{switch}</nav>
</header>
<main id="content">
{body}
</main>
<footer>
  <p>{t['footer']} <a href="mailto:{CONTACT}">{CONTACT}</a></p>
  <p><a href="{home}privacy/">{t['nav_privacy']}</a></p>
</footer>
</body>
</html>
'''


def compare(t, key, caption):
    return f'''<figure class="compare">
  <div class="frame">
    <img src="/img/{key}-after.jpg" alt="{html.escape(t['after_alt'] + ' ' + caption[0])}" loading="lazy">
    <img class="before" src="/img/{key}-before.jpg" alt="{html.escape(t['before_alt'] + ' ' + caption[0])}" loading="lazy">
    <span class="tag left" aria-hidden="true">{t['before']}</span><span class="tag right" aria-hidden="true">{t['after']}</span>
    <input type="range" min="0" max="100" value="50" aria-label="{html.escape(t['slider'] + ': ' + caption[0])}">
  </div>
  <figcaption><strong>{caption[0]}</strong> {caption[1]}</figcaption>
</figure>'''


def home_page(lang, release):
    t = LANGUAGES[lang]
    code = lang
    features = ''.join(f'<li><h3>{title}</h3><p>{text}</p></li>' for title, text in t['features'])
    cards = []
    for key in ('windows', 'linux', 'android'):
        if key not in release:
            cards.append(f'''<article class="card">
  <h3>{t[f'{key}_title']} <span class="badge">{t['soon']}</span></h3>
  <p class="muted">{t[f'{key}_requires']}</p>
  <p>{t[f'{key}_soon']}</p>
</article>''')
            continue
        r = release[key]
        steps = ''.join(f'<li>{s}</li>' for s in t[f'{key}_install'])
        cards.append(f'''<article class="card">
  <h3>{t[f'{key}_title']} <span class="badge">{t['beta']}</span></h3>
  <p class="muted">{t[f'{key}_requires']}</p>
  <p><a class="button primary" href="{r['url']}">{t[f'{key}_button']}</a> <span class="muted">{VERSION} · {r['size']}</span></p>
  <ol>{steps}</ol>
  <details><summary>{t['verify']}</summary><p class="muted">SHA-256</p><code>{r['sha256']}</code></details>
</article>''')
    examples = ''.join(compare(t, key, t[f'example_{key}']) for key in ('dark', 'coffee', 'cat'))
    body = f'''<section class="hero">
  <div>
    <h1>{t['headline']}</h1>
    <p class="lead">{t['lead']}</p>
    <p class="actions"><a class="button primary" href="#download">{t['get']}</a> <a class="button" href="{t['path']}guide/">{t['nav_guide']}</a></p>
    <p class="muted">{t['promise']}</p>
  </div>
  <img class="shot" src="/img/win-{code}.jpg" alt="{html.escape(t['shot_windows'])}" width="1400" height="1029">
</section>
<section>
  <h2>{t['examples_title']}</h2>
  <p>{t['examples_intro']}</p>
  <div class="examples">{examples}</div>
</section>
<section class="shops">
  <h2>{t['features_title']}</h2>
  <ul class="features">{features}</ul>
</section>
<section class="phone">
  <div>
    <h2>{t['phone_title']}{'' if 'android' in release else f' <span class="badge">{t["soon"]}</span>'}</h2>
    <p>{t['phone_text']}</p>
  </div>
  <img class="shot" src="/img/android-{code}.jpg" alt="{html.escape(t['shot_android'])}" width="540" height="1101" loading="lazy">
</section>
<section id="download">
  <h2>{t['download_title']}</h2>
  <p>{t['download_intro']}</p>
  <div class="cards">{''.join(cards)}</div>
</section>'''
    return layout(lang, '', t['title'], body)


def guide_page(lang):
    t = LANGUAGES[lang]
    sections = ''.join(f'<h2>{title}</h2><ol>{"".join(f"<li>{s}</li>" for s in steps)}</ol>' for title, steps in t['guide'])
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in t['faq'])
    body = f'<article class="prose"><h1>{t["guide_title"]}</h1><p class="lead">{t["guide_intro"]}</p>{sections}<h2>{t["faq_title"]}</h2>{faq}</article>'
    return layout(lang, 'guide/', f'{t["guide_title"]} · Claria', body)


def privacy_page(lang):
    t = LANGUAGES[lang]
    app = ''.join(f'<li>{s}</li>' for s in t['privacy_app'])
    site = ''.join(f'<li>{s}</li>' for s in t['privacy_site'])
    body = f'''<article class="prose"><h1>{t['privacy_title']}</h1><p class="muted">{t['privacy_updated']}</p>
<h2>{t['privacy_app_title']}</h2><ul>{app}</ul>
<h2>{t['privacy_site_title']}</h2><ul>{site}</ul>
<h2>{t['privacy_contact_title']}</h2><p>{t['privacy_contact']} <a href="mailto:{CONTACT}">{CONTACT}</a></p></article>'''
    return layout(lang, 'privacy/', f'{t["privacy_title"]} · Claria', body)


def main():
    release = release_info(Path(sys.argv[1]))
    for lang, t in LANGUAGES.items():
        folder = ROOT / t['path'].strip('/')
        for page, text in (('', home_page(lang, release)), ('guide', guide_page(lang)), ('privacy', privacy_page(lang))):
            (folder / page).mkdir(parents=True, exist_ok=True)
            (folder / page / 'index.html').write_text(text, encoding='utf-8', newline='\n')
    (ROOT / '.nojekyll').touch()
    for key, r in release.items():
        print(f'{key}: {r["name"]} {r["size"]} {r["sha256"]}')


if __name__ == '__main__':
    main()
