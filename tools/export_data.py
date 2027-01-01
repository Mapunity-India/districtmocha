#!/usr/bin/env python3
"""Build the data files India Together reads, from the district pages.

    python3 tools/export_data.py

Writes data/index.json and data/<state>.json. The layout is the consuming agent's
spec: files at districtmocha.in/data/, plain text only, six baseline keys by name,
strengths/challenges/opportunities in page order, lakh and crore written in full.

District Mocha stays the only place this content is written. Nothing here edits a
page; it reads them and writes the export.
"""
import datetime
import glob
import hashlib
import html
import json
import os
import re
import subprocess

from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://districtmocha.in'
OUT = os.path.join(ROOT, 'data')

# A state goes in the index only when every district has a page.
# slug: (name as readers see it, the number of districts the state has)
STATES = {
    'karnataka': ('Karnataka', 31),
}

BASELINE_KEYS = {
    'Population': 'population',
    'Per Capita Income': 'income_per_person',
    'GDDP': 'economy_size',
    'Literacy (age 7+)': 'literacy',
    'HDI': 'hdi',
    'Agri/Ind/Ser %': 'sector_mix',
}

# LGD district codes, from the Bharatlas lgd_districts layer (field dist_lgd).
# Kept exactly as LGD gives them; never renumbered.
LGD = {
    'bagalkot': '524', 'ballari': '528', 'belagavi': '527',
    'bengaluru-rural': '526', 'bengaluru-urban': '525', 'bidar': '529',
    'chamarajanagar': '531', 'chikkaballapura': '630', 'chikkamagaluru': '532',
    'chitradurga': '533', 'dakshina-kannada': '534', 'davanagere': '535',
    'dharwad': '536', 'gadag': '537', 'hassan': '539', 'haveri': '540',
    'kalaburagi': '538', 'kodagu': '541', 'kolar': '542', 'koppal': '543',
    'mandya': '544', 'mysuru': '545', 'raichur': '546', 'ramanagara': '631',
    'shivamogga': '547', 'tumakuru': '548', 'udupi': '549',
    'uttara-kannada': '550', 'vijayanagara': '738', 'vijayapura': '530',
    'yadgir': '635',
}

# The page still uses the older spelling of this name.
RENAMED = {'Chikmagalur': 'Chikkamagaluru'}


def text(node):
    """Plain text: tags stripped, entities decoded, runs of space collapsed."""
    if node is None:
        return ''
    return re.sub(r'\s+', ' ', html.unescape(node.get_text(' '))).strip()


def units(s):
    """Write lakh and crore in full, and close the gap before a percent sign."""
    s = re.sub(r'₹\s?(\d[\d,.]*)\s*L\b', r'₹\1 lakh', s)
    s = re.sub(r'(?<!₹)(\d[\d,.]*)\s*L\b', r'\1 lakh', s)
    s = re.sub(r'₹\s?(\d[\d,.]*)\s*Cr\b', r'₹\1 crore', s)
    s = re.sub(r'(?<!\d\s)(\d[\d,.]*)\s*Cr\b', r'\1 crore', s)
    s = re.sub(r'(\d)\s+%', r'\1%', s)
    return s


def clean(s):
    return units(re.sub(r'\s+', ' ', s).strip())


def slug_of(name):
    s = name.lower().replace('&', 'and')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def last_changed(path):
    out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path],
                         cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return out or datetime.date.today().isoformat()


def read_district(path):
    soup = BeautifulSoup(open(path, encoding='utf-8').read(), 'html.parser')

    name = clean(text(soup.find('h1')))
    name = RENAMED.get(name, name)

    baseline = {}
    for item in soup.select('.card--baseline .baseline-item'):
        label = text(item.select_one('.baseline-item__label'))
        key = BASELINE_KEYS.get(label)
        if not key:
            raise SystemExit(f'{path}: unknown baseline label {label!r}')
        baseline[key] = {
            'value': clean(text(item.select_one('.baseline-item__val'))),
            'period': clean(text(item.select_one('.baseline-item__year'))),
            'note': clean(text(item.select_one('.baseline-item__delta'))),
        }
    missing = [k for k in BASELINE_KEYS.values() if k not in baseline]
    if missing:
        raise SystemExit(f'{path}: baseline missing {missing}')

    def points(cls):
        return [{
            'heading': clean(text(it.select_one('.item__title'))),
            'detail': clean(text(it.select_one('.item__desc'))),
        } for it in soup.select(f'.card--{cls} .item')]

    state_dir, filename = os.path.relpath(path, ROOT).split(os.sep)
    return {
        'name': name,
        'slug': slug_of(name),
        'lgd': LGD[slug_of(name)],
        'url': f'{SITE}/{state_dir}/{filename}',
        'updated': last_changed(path),
        'tagline': clean(text(soup.select_one('.header__sub'))),
        'baseline': baseline,
        'strengths': points('strengths'),
        'challenges': points('challenges'),
        'opportunities': points('opportunities'),
    }


def district_pages(state_slug):
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, state_slug, '*.html'))):
        if os.path.basename(p).endswith('-review.html'):
            continue
        if 'card--baseline' in open(p, encoding='utf-8').read():
            out.append(p)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    today = datetime.date.today().isoformat()
    index = {'format': 1, 'updated': '', 'states': []}
    latest = ''
    seen = set()

    for state_slug, (state_name, expected) in STATES.items():
        pages = district_pages(state_slug)
        if len(pages) != expected:
            raise SystemExit(f'{state_name}: {len(pages)} district pages, expected {expected}')

        districts = [read_district(p) for p in pages]
        for d in districts:
            if d['slug'] in seen:
                raise SystemExit(f"duplicate slug {d['slug']}")
            seen.add(d['slug'])
            if not d.get('lgd'):
                raise SystemExit(f"{d['slug']}: no LGD code")
        codes = [d['lgd'] for d in districts]
        if len(set(codes)) != len(codes):
            raise SystemExit('two districts share an LGD code')

        # The state's date is the latest of its districts' dates, and the hash covers the
        # districts alone: re-running the export on a day when nothing changed must leave
        # both unchanged, or the consuming site refetches for nothing.
        state_date = max(d['updated'] for d in districts)
        blob = json.dumps({'format': 1, 'state': state_name, 'slug': state_slug,
                           'updated': state_date, 'districts': districts},
                          ensure_ascii=False, indent=1) + '\n'
        with open(os.path.join(OUT, f'{state_slug}.json'), 'w', encoding='utf-8') as fh:
            fh.write(blob)

        content = json.dumps(districts, ensure_ascii=False, sort_keys=True)
        index['states'].append({'name': state_name, 'slug': state_slug,
                                'districts': len(districts),
                                'data': f'{SITE}/data/{state_slug}.json',
                                'updated': state_date,
                                'hash': hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]})
        latest = max(latest, state_date)
        print(f'{state_name}: {len(districts)} districts -> data/{state_slug}.json')

    index['updated'] = latest or today
    with open(os.path.join(OUT, 'index.json'), 'w', encoding='utf-8') as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1)
        fh.write('\n')
    print('data/index.json')


if __name__ == '__main__':
    main()
