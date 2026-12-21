#!/usr/bin/env python3
"""Track cards that can't be played on MTGO yet.

Checks every card in decks/**/*.txt plus the names in mtgo-watchlist.txt
against Scryfall. A card counts as "on MTGO" once any printing of it has an MTGO
catalog id on Scryfall (mtgo_id). Scryfall's "games"/in:mtgo field is not
enough: Commander precon sets waiting in the MTGO backlog (e.g. Star Trek
Commander) are listed as MTGO games before the cards exist online. Results go to mtgo-status.json.

Prints a Markdown report of cards that reached MTGO since the last run to
the file named by --report (empty file if none), so the workflow can open
an issue.
"""
import argparse
import datetime
import glob
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCHLIST = os.path.join(ROOT, "mtgo-watchlist.txt")
STATUS = os.path.join(ROOT, "mtgo-status.json")
HEADERS = {"User-Agent": "mtg-recorder-mtgo-watch/1.0", "Accept": "application/json"}
LINE = re.compile(r"^\s*\d+x?\s+(.+?)\s*$")


def deck_cards():
    found = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "decks", "**", "*.txt"), recursive=True)):
        rel = os.path.relpath(path, os.path.join(ROOT, "decks"))
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = LINE.match(line)
                if m:
                    found.setdefault(m.group(1), set()).add(rel)
    return found


def watchlist_cards():
    if not os.path.exists(WATCHLIST):
        return []
    with open(WATCHLIST, encoding="utf-8") as f:
        return [l.split("#", 1)[0].strip() for l in f if l.split("#", 1)[0].strip()]


def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:  # search with no matches
                return {"data": []}
            if attempt == 3 or e.code not in (429, 500, 502, 503, 504):
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0))
        except urllib.error.URLError:
            if attempt == 3:
                raise
        time.sleep(2 ** (attempt + 1))


def search(query):
    """Every printing matching a Scryfall query.

    Returns (names, online): all card and face names seen, and the names
    with at least one printing that has an MTGO id. Names are lowercased.
    """
    names, online = set(), set()
    url = "https://api.scryfall.com/cards/search?unique=prints&q=" + urllib.parse.quote(query)
    while url:
        data = get(url)
        time.sleep(0.6)  # Scryfall allows about 2 search requests a second
        for card in data.get("data", []):
            card_names = {card["name"].lower()} | {f["name"].lower() for f in card.get("card_faces", [])}
            names |= card_names
            if card.get("mtgo_id") or card.get("mtgo_foil_id"):
                online |= card_names
        url = data.get("next_page")
    return names, online


def exact_or(names):
    return "(" + " or ".join('!"%s"' % n.replace('"', "") for n in names) + ")"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="mtgo-report.md")
    args = ap.parse_args()

    decks = deck_cards()
    watch = watchlist_cards()
    basics = {"plains", "island", "swamp", "mountain", "forest", "wastes"}
    names = sorted((set(decks) | set(watch)) - {n for n in decks if n.lower() in basics}, key=str.lower)

    exists, online = set(), set()
    for i in range(0, len(names), 30):
        found, found_online = search(exact_or(names[i:i + 30]))
        exists |= found
        online |= found_online

    old = {}
    if os.path.exists(STATUS):
        with open(STATUS, encoding="utf-8") as f:
            old = json.load(f).get("cards", {})

    today = datetime.date.today().isoformat()
    cards, newly_online, unknown = {}, [], []
    for n in names:
        key = n.lower()
        if key not in exists:
            unknown.append(n)
            continue
        is_online = key in online
        prev = old.get(n)
        if is_online and (prev is None or prev.get("online")):
            continue  # always been online: not worth tracking
        entry = {
            "online": is_online,
            "decks": sorted(decks.get(n, [])),
            "watchlist": n in watch,
            "first_seen_paper_only": (prev or {}).get("first_seen_paper_only", today),
        }
        if is_online:
            entry["reached_mtgo"] = (prev or {}).get("reached_mtgo", today)
            if prev and not prev.get("online"):
                newly_online.append(n)
        cards[n] = entry

    with open(STATUS, "w", encoding="utf-8") as f:
        json.dump({"cards": cards, "not_on_scryfall": unknown}, f, indent=2, ensure_ascii=False)
        f.write("\n")

    with open(args.report, "w", encoding="utf-8") as f:
        if newly_online:
            f.write("These cards now have an MTGO printing on Scryfall, so they can be played online:\n\n")
            for n in newly_online:
                d = cards[n]["decks"]
                where = ", ".join(d[:5]) + (" and %d more" % (len(d) - 5) if len(d) > 5 else "") if d else "watchlist only"
                url = "https://scryfall.com/search?q=" + urllib.parse.quote('!"%s" game:mtgo' % n) + "&unique=prints"
                f.write("- [%s](%s) (in: %s)\n" % (n, url, where))
            f.write("\nYou can remove them from `mtgo-watchlist.txt` once you've seen this.\n")

    paper_only = [n for n, c in cards.items() if not c["online"]]
    print("Checked %d cards. Paper-only: %s" % (len(names), ", ".join(paper_only) or "none"))
    print("Newly on MTGO: %s" % (", ".join(newly_online) or "none"))
    if unknown:
        print("Not found on Scryfall (check spelling): %s" % ", ".join(unknown))


if __name__ == "__main__":
    main()
