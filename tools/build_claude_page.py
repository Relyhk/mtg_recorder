#!/usr/bin/env python3
"""Build the version of the app that runs as a claude.ai page, where "Opponent Played By: Claude" works.

    python3 tools/build_claude_page.py build/claude-page [--notes opponent_brains.json]

claude.ai pages can't load anything from other sites, so the build puts what the app would load
(decks, card data, matchup notes) in JSON files beside a copy of index.html, and a short script at
the top of the page answers the app's requests from them. index.html itself is not changed.
Without --notes the AI plays without matchup notes. Never commit the output: it holds a copy of them.
"""
import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_FIELDS = ['name', 'layout', 'cmc', 'mana_cost', 'type_line', 'oracle_text', 'power', 'toughness']
SEARCH = ('A Magic: The Gathering playtest recorder. Pick two Pauper decks, play a game on a dark board with hands, lands, '
          'creatures, the stack and graveyards, and get a full text log. One side can be played by Claude, '
          'with its hand hidden and its turns automatic. Also: goldfishing tool, MTG practice table.')

SHIM = '''<script>
// claude.ai blocks other sites, so requests for decks, card data and notes are answered from this page's own files
(() => {
  const realFetch = window.fetch.bind(window);
  const files = {};
  const load = name => files[name] ||= realFetch(name).then(r => {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }).catch(e => { delete files[name]; throw e; });
  const answer = (body, status = 200) => new Response(typeof body === 'string' ? body : JSON.stringify(body), { status });
  const normalize = name => name.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').toLowerCase();

  window.fetch = async (url, options) => {
    const address = String(url);
    if (address.startsWith('decks/')) {
      const text = (await load('decks.json'))[decodeURIComponent(address.slice(6))];
      return text === undefined ? answer('', 404) : answer(text);
    }
    if (address.startsWith('https://api.scryfall.com/cards/collection')) {
      const cards = await load('cards.json');
      const wanted = new Set(JSON.parse(options.body).identifiers.map(i => normalize(i.name)));
      return answer({ data: cards.filter(c => [c.name, ...(c.card_faces || []).map(f => f.name)].some(n => wanted.has(normalize(n)))) });
    }
    if (address.includes('opponent_brains.json')) return answer(await load('notes.json'));
    return realFetch(url, options);
  };
})();
</script>
'''


def get_card_names(deck_texts):
    names = set()
    for text in deck_texts:
        for line in text.splitlines():
            match = re.match(r'\s*(?:\d+x?\s+)(.+?)\s*$', line)
            if match:
                names.add(re.sub(r'\s*\(.*$| Token$', '', match[1]).strip())
    return sorted(names)


def fetch_cards(names):
    cards, missing = [], []
    for start in range(0, len(names), 75):  # Scryfall's limit per request
        body = json.dumps({'identifiers': [{'name': n} for n in names[start:start + 75]]}).encode()
        request = urllib.request.Request('https://api.scryfall.com/cards/collection', body, {
            'Content-Type': 'application/json', 'Accept': 'application/json', 'User-Agent': 'deck-card-data/1.0'})
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
        cards += result['data']
        missing += [i['name'] for i in result['not_found']]
        time.sleep(0.1)

    def keep(card):
        kept = {k: card[k] for k in CARD_FIELDS if k in card}
        if 'card_faces' in card:
            kept['card_faces'] = [keep(face) for face in card['card_faces']]
        return kept
    return [keep(c) for c in cards], missing


def replace_once(text, old, new):
    if text.count(old) != 1:
        sys.exit(f'index.html should contain this once: {old}')
    return text.replace(old, new)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', type=Path)
    parser.add_argument('--notes', type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    decks = {p.relative_to(ROOT / 'decks').as_posix(): p.read_text() for p in sorted((ROOT / 'decks').rglob('*')) if p.is_file()}
    cards, missing = fetch_cards(get_card_names(t for name, t in decks.items() if name.endswith('.txt')))
    notes = json.loads(args.notes.read_text()) if args.notes else {'updated': '', 'general': '', 'matchups': {}}

    page = (ROOT / 'index.html').read_text()
    page = replace_once(page, '<link rel="manifest" href="manifest.json">\n', '')
    page = replace_once(page, '<link rel="apple-touch-icon" href="icon-192.png">\n', '')
    title = '<title>MTG Playtest Recorder</title>\n'
    page = replace_once(page, title, f'{title}<meta name="claude:search" content="{SEARCH}">\n{SHIM}')

    (args.out / 'index.html').write_text(page)
    (args.out / 'decks.json').write_text(json.dumps(decks, ensure_ascii=False, indent=0))
    (args.out / 'cards.json').write_text('[\n' + ',\n'.join(json.dumps(c, ensure_ascii=False) for c in cards) + '\n]\n')
    (args.out / 'notes.json').write_text(json.dumps(notes, ensure_ascii=False, indent=1))
    print(f'{len(decks)} deck files, {len(cards)} cards, {len(notes["matchups"])} matchups in {args.out}')
    if missing:
        print('Not on Scryfall:', ', '.join(missing))


if __name__ == '__main__':
    main()
