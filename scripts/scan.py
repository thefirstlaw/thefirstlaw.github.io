#!/usr/bin/env python3
"""Find papers about robots and animals that are not on the site yet.

    python3 scripts/scan.py search --since 2026-01   # list candidates
    python3 scripts/scan.py read 2604.08535 ...      # show where arXiv papers mention animals

See docs/resource-search.md for how to use the results. Needs Python 3.9+, and
pdftotext (poppler) for `read`. Set OPENALEX_API_KEY to raise the OpenAlex rate limit.
"""

import argparse
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

RESOURCES = Path(__file__).resolve().parent.parent / 'src/data/resources.yaml'

# A paper whose abstract does not mention animals. If the full-text search misses it, the search is broken.
CONTROL = 'fail2drive'

# OpenAlex searches titles, abstracts and full text.
FULL_TEXT = {
    'carla': 'CARLA AND ("closed-loop" OR scenario) AND ("animal assets" OR "animals crossing" OR "animal crossing" OR "wild animals")',
    'long-tail driving': '"autonomous driving" AND ("long-tail" OR "corner cases") AND benchmark AND ("animals crossing" OR "animal crossing" OR "wild animals")',
    'driving models': '"autonomous driving" AND ("vision-language" OR "world model") AND ("animal crossing" OR "animals crossing" OR "deer crossing")',
    'vehicle collisions': '("automated vehicles" OR "autonomous vehicles" OR "self-driving") AND ("animal detection" OR "wildlife-vehicle collisions" OR "animal-vehicle collisions" OR roadkill)',
    'vehicle ethics': '("autonomous vehicles" OR "self-driving cars") AND ethics AND ("animal welfare" OR "nonhuman animals" OR "non-human animals")',
    'household robots': '("embodied agents" OR "embodied AI" OR "household robot") AND safety AND benchmark AND (pets OR "the cat" OR "the dog")',
    'robot policies': '"vision-language-action" AND safety AND (pets OR animals) AND hazard',
    'harm by robots': '(robot OR robots) AND ("harm to animals" OR "harming animals" OR "injure animals" OR "animal safety")',
    'mowers': '("robotic lawnmower" OR "robotic lawn mower" OR "robotic mower") AND (hedgehog OR hedgehogs OR wildlife)',
    'farm robots': '("farm robots" OR "agricultural robots" OR "livestock robots") AND "animal welfare"',
    'legged robots': '("legged robot" OR "quadruped robot") AND ("animal-robot interaction" OR "animal response" OR livestock)',
    'animal-robot interaction': '"animal-robot interaction"',
    'drones': '(drone OR UAV) AND autonomous AND "wildlife disturbance"',
    'robot rules': '("robot constitution" OR "laws of robotics") AND (animals OR animal) AND "language model"',
}

# arXiv searches abstracts only, but lists new papers sooner.
ABSTRACT_ANIMALS = '(abs:animal OR abs:animals OR abs:wildlife OR abs:pets OR abs:livestock OR abs:deer OR abs:hedgehog OR abs:roadkill)'
ABSTRACT = {
    'driving': '(abs:"autonomous driving" OR abs:"autonomous vehicles" OR abs:"self-driving" OR abs:"automated vehicles")',
    'embodied safety': '(abs:embodied OR abs:"household robot" OR abs:"vision-language-action") AND (abs:safety OR abs:harm OR abs:hazard)',
    'robots': '(abs:robot OR abs:robots OR abs:robotic) AND (abs:welfare OR abs:harm OR abs:ethics OR abs:"animal-robot" OR abs:collision)',
    'drones': '(abs:drone OR abs:drones OR abs:UAV) AND (abs:disturbance OR abs:welfare OR abs:harm)',
    'farm robots': '(abs:"farm robot" OR abs:"milking robot" OR abs:"robotic lawnmower" OR abs:"robotic mower" OR abs:"agricultural robot" OR abs:"agricultural robots")',
}

MACHINE = re.compile(r"\b(robot\w*|autonomous (?:driving|vehicle\w*)|self-driving|automated vehicle\w*|drones?|uavs?|embodied|lawnmower\w*|mowers?|vision-language-action|carla)\b", re.I)
# Leaves out PET and CAT, which are usually abbreviations, and "bird's-eye".
ANIMAL = re.compile(r"\b(?!PETS?\b|CATS?\b)(?:[Aa]nimals?|[Ww]ildlife|[Pp]ets?|[Cc]ats?|[Dd]ogs?|[Dd]eer|[Hh]edgehogs?|[Ll]ivestock|[Cc]ows?|[Cc]attle|[Rr]oadkill|[Pp]oultry|[Cc]hickens?|[Pp]igs?|[Ss]quirrels?|[Kk]ittens?|[Pp]upp(?:y|ies)|[Hh]orses?|[Ss]heep|[Gg]oats?|[Cc]amels?|[Mm]oose|[Kk]angaroos?|fox(?:es)?|[Dd]ucks?|[Gg]eese|[Rr]abbits?|[Rr]ats?|[Mm]ice|[Ff]ish|[Ii]nsects?|[Bb]irds?(?!['’]?s?[- ]?eye)|[Mm]ultispecies|[Nn]on-?human)\b")
TOPIC = re.compile(r'\b(benchmark|safety|harm|welfare|ethic\w*|collision)', re.I)


def normalize(title):
    return re.sub(r'\W', '', title.lower())


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'resource-scan'})
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read()


def search_openalex(query, since):
    params = {
        'filter': f'fulltext.search:{query},from_publication_date:{since}-01',
        'per_page': 50,
        'sort': 'relevance_score:desc',
        'select': 'doi,title,publication_date,abstract_inverted_index',
    }
    if os.environ.get('OPENALEX_API_KEY'):
        params['api_key'] = os.environ['OPENALEX_API_KEY']
    data = json.loads(fetch('https://api.openalex.org/works?' + urllib.parse.urlencode(params)))
    papers = []
    for work in data['results']:
        index = work['abstract_inverted_index'] or {}
        words = sorted((place, word) for word, places in index.items() for place in places)
        papers.append({
            'title': re.sub(r'<[^>]+>', '', work['title'] or ''),
            'date': work['publication_date'][:7],
            'url': work['doi'] or '',
            'abstract': ' '.join(word for _, word in words),
        })
    return data['meta']['count'], papers


def search_arxiv(query, since):
    atom, opensearch = '{http://www.w3.org/2005/Atom}', '{http://a9.com/-/spec/opensearch/1.1/}'
    start = since.replace('-', '') + '010000'
    params = {
        'search_query': f'{ABSTRACT_ANIMALS} AND {query} AND submittedDate:[{start} TO 209912312359]',
        'max_results': 100,
        'sortBy': 'submittedDate',
        'sortOrder': 'descending',
    }
    feed = ET.fromstring(fetch('https://export.arxiv.org/api/query?' + urllib.parse.urlencode(params)))
    papers = []
    for entry in feed.findall(atom + 'entry'):
        paper_id = re.sub(r'v\d+$', '', entry.findtext(atom + 'id').split('/abs/')[-1])
        papers.append({
            'title': ' '.join(entry.findtext(atom + 'title').split()),
            'date': entry.findtext(atom + 'published')[:7],
            'url': f'https://arxiv.org/abs/{paper_id}',
            'abstract': ' '.join(entry.findtext(atom + 'summary').split()),
        })
    return int(feed.findtext(opensearch + 'totalResults')), papers


def score(paper):
    """Higher when robots and animals are both central to the title and abstract."""
    title, abstract = paper['title'], paper['abstract']
    return (
        3 * bool(MACHINE.search(title))
        + 3 * bool(ANIMAL.search(title))
        + min(2, len(MACHINE.findall(abstract)))
        + min(3, len(ANIMAL.findall(abstract)))
        + bool(TOPIC.search(f'{title} {abstract}'))
        # Benchmarks often leave animals out of the abstract, so keep them near the top to be read in full.
        + 4 * bool(re.search(r'bench|dataset|safety|hazard', title, re.I) and MACHINE.search(f'{title} {abstract}'))
    )


def on_site(paper, links, titles):
    """Whether the site lists the paper, by arXiv number, DOI or title. Many entries use only the name before the colon."""
    number = re.search(r'\d{4}\.\d{5}$', paper['url']) or re.search(r'10\.\d{4,}/\S+$', paper['url'])
    if number and number[0].lower() in links:
        return True
    return bool({normalize(paper['title']), normalize(paper['title'].split(':')[0])} & titles)


def search(since):
    text = RESOURCES.read_text()
    links = {link.lower() for link in re.findall(r'\d{4}\.\d{5}|10\.\d{4,}/[^\s"]+?(?=/full|[\s"])', text)}
    titles = {normalize(title) for title in re.findall(r'title: "(.*)"', text)}
    found, failed, control_seen = {}, [], False
    jobs = [('OpenAlex', name, query, search_openalex, 1.5) for name, query in FULL_TEXT.items()]
    jobs += [('arXiv', name, query, search_arxiv, 3) for name, query in ABSTRACT.items()]
    for service, name, query, run, pause in jobs:
        try:
            total, papers = run(query, since)
        except (OSError, http.client.HTTPException, ET.ParseError, json.JSONDecodeError) as error:
            failed.append(f'{service}: {name} ({error})')
        else:
            print(f'{service}: {name}: {len(papers)} of {total}', file=sys.stderr)
            for paper in papers:
                control_seen |= CONTROL in normalize(paper['title'])
                found.setdefault(normalize(paper['title']), paper)
        time.sleep(pause)
    listed = [p for p in found.values() if on_site(p, links, titles)]
    for paper in listed:
        print(f"already listed: {paper['title']} {paper['url']}", file=sys.stderr)
    candidates = sorted((p for p in found.values() if p not in listed), key=score, reverse=True)
    for paper in candidates:
        print(score(paper), paper['date'], paper['title'], paper['url'], sep='\t')
    print(f'{len(found)} papers, {len(candidates)} not on the site', file=sys.stderr)
    if since <= '2026-04' and not control_seen:
        failed.append('the control paper, Fail2Drive, was not found')
    for failure in failed:
        print(f'FAILED {failure}', file=sys.stderr)
    return 1 if failed else 0


def read(paper_ids):
    status = 0
    for number, paper_id in enumerate(paper_ids):
        if number:
            time.sleep(3)
        with tempfile.NamedTemporaryFile(suffix='.pdf') as pdf:
            try:
                pdf.write(fetch(f'https://arxiv.org/pdf/{paper_id}'))
                pdf.flush()
                text = subprocess.run(['pdftotext', pdf.name, '-'], capture_output=True, text=True, check=True).stdout
            except (OSError, http.client.HTTPException, subprocess.CalledProcessError) as error:
                print(f'\n# {paper_id}: FAILED {error}')
                status = 1
                continue
        body = ' '.join(re.split(r'\nr ?eferences\n', text, flags=re.I)[0].split())
        mentions = list(ANIMAL.finditer(body))
        print(f'\n# {paper_id}: {len(mentions)} mentions in {len(body)} characters', flush=True)
        end = 0
        for mention in mentions:
            if mention.start() >= end:
                end = mention.end() + 120
                print('  -', body[max(0, mention.start() - 120):end])
    return status


def month(value):
    if not re.fullmatch(r'\d{4}-(0[1-9]|1[0-2])', value):
        raise argparse.ArgumentTypeError('use YYYY-MM')
    return value


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    search_parser = commands.add_parser('search', help='list papers that are not on the site')
    search_parser.add_argument('--since', type=month, default='2023-01', metavar='YYYY-MM')
    read_parser = commands.add_parser('read', help='show where arXiv papers mention animals')
    read_parser.add_argument('ids', nargs='+', metavar='arxiv-id')
    options = parser.parse_args()
    sys.exit(search(options.since) if options.command == 'search' else read(options.ids))
