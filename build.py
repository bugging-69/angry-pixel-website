#!/usr/bin/env python3
"""Builds the Angry Pixel Studio website into dist/. Run: python3 build.py   (no packages needed)"""
import pathlib, shutil

SITE = 'https://angrypixelstudio.com'
EMAIL = 'hello@angrypixelstudio.com'
# Fill these in after the KVK registration and run this file again. Empty lines stay off the site.
BUSINESS = {
    'Registered name': '',   # the exact name in the KVK register
    'Address': '',
    'Phone': '',
    'KVK': '',
    'VAT ID': '',            # btw-identificatienummer
}
ROOT = pathlib.Path(__file__).parent
OUT = ROOT / 'dist'
YEAR = 2026  # fixed, so the weekly check compares equal files

MARK = 'M0 0h9v1h1v1h1v1h1v9h-12zM2 4h1v1h1v1h1v1h-3zM10 4h-1v1h-1v1h-1v1h3zM3 8h6v1h1v1h-2v-1h-4v1h-2v-1h1z'
EYES = 'M2 4h1v1h1v1h1v1h-3zM10 4h-1v1h-1v1h-1v1h3z'


def img(name, alt, cls='', eager=False, sizes='100vw'):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    from_w = {'eggs-park': (1600, 688), 'star-art': (880, 820)}.get(name, (1600, 900))
    big = from_w[0]
    return (f'<img src="img/{name}.webp" srcset="img/{name}-s.webp 800w, img/{name}.webp {big}w" sizes="{sizes}" '
            f'width="{from_w[0]}" height="{from_w[1]}" alt="{alt}" {load}{f" class={cls}" if cls else ""}>')


GAMES = [
    dict(slug='walking-on-eggshells', cls='eggs', title='Walking on Eggshells', kind='Narrative game', on='Windows PC',
         status='In development',
         short='You are eight years old and dinner is ready. Grow up with a father who has to be right, learn to see what is really being said, and decide at eighteen who you are going to be.',
         intro='A story about growing up in a house where everyone watches their words. You play one life from age 8 to 31, walk through the rooms where it happened, and choose what to say when saying anything costs you.',
         lead=('eggs-kitchen', 'A family kitchen in the evening. Two parents stand by the stove, and a letter lies on the table.'),
         points=[('One life, 40 scenes', 'Report cards, a savings jar, a first flat, a voicemail you don’t want to play. A single playthrough takes you through 30 or 31 of them.'),
                 ('Three roads at eighteen', 'Work hard enough to be enough, keep the peace, or leave. Each road has its own scenes and its own endings.'),
                 ('Clarity is a skill', 'With enough clarity you notice when a memory is being rewritten, and answers open up that weren’t there before.'),
                 ('Eight endings', 'Hopeful ones and hard ones. The last one is hidden, and you can’t reach it alone.')],
         shots=[('eggs-table', 'Age 8, the dining table'), ('eggs-moving', 'Age 18, moving day'), ('eggs-brunch', 'Age 22, brunch'), ('eggs-park', 'Age 31, looking back')],
         extra='''<section class="care"><h2>Before you play</h2>
<p>This game is about a controlling parent. It includes verbal hostility, manipulation, money used as pressure, comments about food and bodies, favouritism between siblings, and medical worries.</p>
<p>You decide how much of that you see:</p>
<ul><li>Set each of the five topics to full, softened, or skipped with a short summary.</li><li>Choose how heavily the story hits you, and change it while you play.</li><li>Skipping a scene never costs you anything.</li></ul></section>'''),
    dict(slug='star-eater', cls='star', title='Dyson Swarm: Star Eater', kind='Incremental game', on='Windows and Android',
         status='In development',
         short='Tap a star. Launch a drone. Launch five thousand more. Wrap the whole thing in panels until it collapses, then go and find a bigger one.',
         intro='Start with one satellite and a small red star. Build a swarm around it, close the shell panel by panel, and eat the star. Then do it again to something much larger.',
         lead=('star-hole', 'A glowing black hole wrapped in a half-finished shell of white panels, with game panels on both sides.'),
         points=[('Five stars, one appetite', 'The story runs from a red dwarf to the black hole at the centre of the galaxy, and takes about an hour on Normal.'),
                 ('Nine ways to harvest', 'From palm-sized satellites to ring habitats and siphons that drink from an event horizon.'),
                 ('A 44-node tech tree', 'Four branches that change how you play, not only how fast the number goes up.'),
                 ('Play it your way', 'Story, separate levels with star ratings, or Endless. Easy to Nightmare, plus a Hardcore switch for people who don’t like saving.')],
         shots=[('star-sun', 'The second star, two thirds enclosed'), ('star-hole', 'The last star of the story')], extra=''),
    dict(slug='breach-protocol', cls='breach', title='Breach Protocol', kind='Roguelite arcade climber', on='Android and PC',
         status='In development, working title',
         short='Dodge, smash bricks, shoot, and survive the arena. Then take your shards home and make the next run ridiculous.',
         intro='A fast neon climber that mixes lane dodging, brick breaking and arena fights in one run. Lose, bank your shards, grow the tech tree, and go again.',
         lead=('breach-hyperdrive', 'A neon arena filled with red and green glowing orbs and a small ship in the middle of it.'),
         points=[('100 levels, 10 bosses', 'Ten sectors, each with a new threat and a boss at the end. The first sector is free.'),
                 ('82 upgrades that stay', 'Eight branches that fuse into each other, all the way to the Breach Singularity.'),
                 ('27 cards that don’t', 'Pick one of three after every arena. Cursed cards are very strong and will hurt you.'),
                 ('No ads, no energy timers', 'It works offline, with touch controls on a phone or a keyboard and mouse on a PC.')],
         shots=[('breach-break-bricks', 'Breaking bricks on the way up'), ('breach-boss-fight', 'Boss fight: Solar Tyrant'), ('breach-choose-upgrade', 'Choosing an upgrade card'), ('breach-tech-tree', 'The tech tree')], extra=''),
]
BY = {g['slug']: g for g in GAMES}


def games_menu(label, cls, current=''):
    items = ''.join(f'<li class="{g["cls"]}"><a href="{g["slug"]}.html"{" aria-current=page" if g["slug"] == current else ""}><b>{g["title"]}</b><span>{g["kind"]}</span></a></li>' for g in GAMES)
    return f'<details class="menu {cls}" name="games"><summary>{label}</summary><div class="panel">{"<p>In development</p>" if cls != "in-hero" else ""}<ul>{items}</ul></div></details>'


def page(name, title, desc, body, og='og.png', index=True):
    here = 'index.html' if name == 'index' else f'{name}.html'
    url = SITE + ('/' if name == 'index' else f'/{name}')
    nav = [('functional.html', 'Functional', name == 'functional'), ('press.html', 'Press', name == 'press'), ('index.html#contact', 'Contact', False)]
    links = games_menu('Games', 'in-nav' + (' here' if name in BY else ''), name) + ''.join(f'<a href="{h}"{" aria-current=page" if cur else ""}>{t}</a>' for h, t, cur in nav)
    biz = ''.join(f'<br>{k}: {v}' for k, v in BUSINESS.items() if v)
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{'' if index else '<meta name="robots" content="noindex">'}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Angry Pixel Studio">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/{og}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#15121C">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="favicon.png" sizes="48x48"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/press-start-2p.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header><a href="index.html"><img src="brand/angry-pixel-logo-for-dark.svg" width="1146" height="420" alt="Angry Pixel Studio, home"></a><nav aria-label="Main">{links}</nav></header>
<main id="main">{body}</main>
<footer><div class="wrap"><div><img src="brand/angry-pixel-logo-white.svg" width="1146" height="420" alt="">© {YEAR} Angry Pixel Studio, the Netherlands{biz}</div>
<nav aria-label="Footer"><a href="mailto:{EMAIL}">{EMAIL}</a><a href="press.html">Press</a><a href="privacy.html">Privacy</a></nav></div></footer>
<script src="site.js"></script>
</body>
</html>
'''
    (OUT / here).write_text(html, encoding='utf-8')


def facts(g):
    return f'<ul class="facts"><li>{g["kind"]}</li><li>{g["on"]}</li><li>{g["status"]}</li></ul>'


def home():
    return f'''
<section class="face">
<svg class="corner" viewBox="0 0 6 5" aria-hidden="true" shape-rendering="crispEdges"><path fill="#15121C" d="M0 0h6v5h-1v-1h-1v-1h-1v-1h-1v-1h-2z"/><path fill="#FF4130" d="M3 .7h.6v.6h-.6zM4.5 0h.6v.6h-.6zM5 1.6h.6v.6h-.6zM4.1 1.9h.4v.4h-.4z"/></svg>
<div><h1>Games with a temper.</h1>
<p>Angry Pixel Studio is a small independent game studio in the Netherlands.</p>
{games_menu('Games in development', 'in-hero')}</div>
<div><button id="poke" type="button" data-mood="cross" aria-label="Poke the angry pixel">
<svg viewBox="1.6 3.6 8.8 6.8" fill="#15121C" shape-rendering="crispEdges" aria-hidden="true"><g class="cross"><path d="{EYES}M3 8h6v1h1v1h-2v-1h-4v1h-2v-1h1z"/></g><g class="shout"><path d="{EYES}M3 8h6v2.4h-6z"/></g><g class="calm"><path d="M2 6h3v.8h-3zM7 6h3v.8h-3zM4 8.6h4v.8h-4z"/></g></svg></button></div>
<div class="temper"><div class="meter" aria-hidden="true">{'<i></i>' * 8}</div><p id="say" role="status">Please don’t poke the pixel.</p></div>
</section>
<section class="about" id="about"><div class="wrap"><div class="stack"><h2>Three games. One bad mood.</h2>
<p>We’re making a family drama, a star-eating idle game and a neon climber. They have very little in common, and that is how we like it.</p>
<p>None of them is out yet. If you want to help test one, email us and say which.</p></div>
<img src="img/runner.gif" width="1280" height="720" alt="The angry pixel runs and jumps over spikes." loading="lazy"></div></section>
<section class="talk" id="contact"><div class="wrap"><div class="stack"><h2>Say something nice. Or don’t.</h2><p>We read everything and answer as soon as we can.</p><a class="btn red" href="mailto:{EMAIL}">Email {EMAIL}</a></div>
<dl><div><dt>Players</dt><dd>Bugs, ideas, or a story about how you lost: tell us which game and which device.</dd></div>
<div><dt>Press and creators</dt><dd>You may stream, record and monetise videos of our games. Logos and screenshots are in the <a href="press.html">press kit</a>.</dd></div>
<div><dt>Business</dt><dd>Publishing, platforms, or anything with a contract attached.</dd></div></dl></div></section>'''


def game(g):
    points = ''.join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a, b in g['points'])
    shots = ''.join(f'<figure>{img(n, c, sizes="(max-width:800px) 100vw, 600px")}<figcaption>{c}</figcaption></figure>' for n, c in g['shots'])
    return f'''<article class="{g['cls']}"><div class="top"><div class="wrap"><h1>{g['title']}</h1><p>{g['intro']}</p>{facts(g)}</div></div>
<div class="lead">{img(*g['lead'], eager=True)}</div>
<div class="body"><div class="wrap"><section class="points">{points}</section>{g['extra']}<section class="gal" aria-label="Screenshots">{shots}</section>
<section class="stack"><h2>Not out yet</h2><p>There is no release date yet. Want to know when it’s ready, or help test it? Email us and say which game.</p><a class="btn" href="mailto:{EMAIL}?subject={g['title'].replace(' ', '%20')}">Email {EMAIL}</a></section></div></div></article>'''


def functional():
    return '''<article class="tools"><div class="top"><div class="wrap"><h1>Functional</h1><p>Not everything we make is a game. This is the useful corner.</p></div></div>
<div class="body"><div class="wrap"><section class="tool"><img src="img/auto-dingen.webp" width="1200" height="630" alt="Auto dingen logo: a rev counter with a spanner as the needle.">
<div class="stack"><h2>Auto dingen</h2><p>A garage app for your own car. Type a Dutch number plate and it fills in the details. After that it remembers what you did, what it cost and what is due next.</p>
<ul class="facts"><li>Web app</li><li>Dutch and English</li><li>Trial version</li></ul><a class="btn red" href="https://auto-dingen.onrender.com/">Open Auto dingen</a></div></section>
<section class="points"><div><h3>Maintenance</h3><p>Log services with photos and receipts, and plan the next one by date or mileage. The APK date appears by itself.</p></div>
<div><h3>Upgrades</h3><p>A build plan in phases, with parts, a budget and suggestions for your goal.</p></div>
<div><h3>Parts</h3><p>Search many shops by name, part number, or the noise your car makes.</p></div>
<div><h3>Nearby</h3><p>Fuel, garages, scrapyards and something to eat, nearest first.</p></div></section>
<p>It is a trial version, so things can break and data can get lost. Auto dingen has its own <a href="https://auto-dingen.onrender.com/privacy">privacy page</a>.</p></div></div></article>'''


def press():
    logos = [('angry-pixel-logo-for-dark', '', 'Logo for dark backgrounds'), ('angry-pixel-logo-for-light', 'l', 'Logo for light backgrounds'), ('angry-pixel-stacked-black', 'l', 'Stacked logo in black'),
             ('angry-pixel-logo-white', 'r', 'White logo'), ('angry-pixel-logo-black', 'l', 'Black logo'), ('angry-pixel-icon', '', 'Icon')]
    l = ''.join(f'<a class="{c}" href="brand/{n}.png"><img src="brand/{n}.svg" alt="{t}" width="300" height="110"></a>' for n, c, t in logos)
    gs = ''.join(f'<h3><a href="{g["slug"]}.html">{g["title"]}</a></h3><p>{g["short"]} {g["kind"]} for {g["on"]}. {g["status"]}.</p>' for g in GAMES)
    return f'''<article class="text"><div class="wrap"><h1>Press kit</h1>
<p>Angry Pixel Studio is a small independent game studio in the Netherlands. Its mascot is a red pixel that is always in a bad mood. Its three games in development are a narrative game about a controlling family, an incremental game about eating stars, and a neon arcade climber.</p>
<h2>Facts</h2><p>Name: Angry Pixel Studio<br>Based in: the Netherlands<br>Website: angrypixelstudio.com<br>Press contact: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<h2>Games</h2>{gs}
<h2>Logos</h2><p>Select a logo to get the PNG. Leave space around it, and don’t recolour, stretch or cheer it up.</p><div class="logos">{l}</div>
<h2>Screenshots</h2><p>Every screenshot on the game pages may be used in coverage of the games. Need a larger one, or something specific? Email us.</p>
<h2>Videos and streams</h2><p>You may stream, record and monetise videos of our games. You don’t need to ask.</p></div></article>'''


def privacy():
    return f'''<article class="text"><div class="wrap"><h1>Privacy</h1>
<p>Last updated: 28 December 2026</p>
<h2>This website</h2><p>This website sets no cookies and has no ads, analytics, tracking or forms. The fonts and pictures come from this site itself, not from another company. Our host, STRATO in Germany, processes technical data such as your IP address, because it needs that to send you the page and keep the site secure. STRATO says it deletes IP addresses from its log files after seven days at most.</p>
<h2>When you email us</h2><p>We use your address and message only to answer you, and delete the conversation when we no longer need it. Our mail runs on Google Workspace, so Google processes it for us. You can ask us to show, correct or delete what we have about you. In the Netherlands you can also complain to the <a href="https://autoriteitpersoonsgegevens.nl/">Autoriteit Persoonsgegevens</a>.</p>
<p>Contact: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<h2 id="breach-protocol">Breach Protocol</h2>
<p><strong>The game does not collect, use or share any personal data.</strong> It has no accounts, no ads, no analytics and no tracking.</p>
<p>Data saved on your device: the game saves your progress, settings, upgrades and the sectors you bought in files on your own device. The game does not send these files to us or anyone else. They stay there until you uninstall the game or clear its data.</p>
<p>Purchases: the store you got the game from handles all purchases, which is Google Play on Android or Steam on PC. We don’t see your payment details. The game asks the store which sectors you own, so that it can unlock them. The store handles your data under its own policy: <a href="https://policies.google.com/privacy">Google</a> or <a href="https://store.steampowered.com/privacy_agreement/">Steam</a>.</p>
<p>Children: the game does not collect data from anyone, including children.</p>
<p>If this policy changes, the new version appears on this page with a new date.</p></div></article>'''


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / 'static', OUT)
    page('index', 'Angry Pixel Studio: games with a temper', 'Independent game studio in the Netherlands, making Walking on Eggshells, Dyson Swarm: Star Eater and Breach Protocol.', home())
    for g in GAMES:
        page(g['slug'], f'{g["title"]} | Angry Pixel Studio', g['short'], game(g))
    page('functional', 'Functional | Angry Pixel Studio', 'Useful apps by Angry Pixel Studio, starting with Auto dingen, a garage app for your own car.', functional())
    page('press', 'Press kit | Angry Pixel Studio', 'Logos, facts, screenshots and video permission for Angry Pixel Studio and its games.', press())
    page('privacy', 'Privacy | Angry Pixel Studio', 'What this website and our games do with your data.', privacy())
    page('404', 'Page not found | Angry Pixel Studio', 'This page does not exist.', '<section class="lost"><img src="img/runner.gif" width="1280" height="720" alt="The angry pixel runs and jumps over spikes."><h1>This page ran away.</h1><a class="btn red" href="index.html">Back to the home page</a></section>', index=False)
    # the 404 page can be shown at any depth
    p = OUT / '404.html'; p.write_text(p.read_text().replace('<head>', '<head>\n<base href="/">', 1))
    urls = ['/'] + [f'/{n}' for n in [*BY, 'functional', 'press', 'privacy']]
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}{u}</loc></url>' for u in urls) + '</urlset>\n')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    print('Built', len(list(OUT.glob('*.html'))), 'pages in', OUT)


main()
