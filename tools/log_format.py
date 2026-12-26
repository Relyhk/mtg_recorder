#!/usr/bin/env python3
"""Refresh the phrase list and fingerprint in LOG_FORMAT.md from index.html.

    python3 tools/log_format.py           update LOG_FORMAT.md
    python3 tools/log_format.py --check   exit 1 if it is out of date

Only the phrase list is generated. When a phrase change alters a rule in the
sections above it, edit those by hand and raise the format version.
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "index.html"
DOC = ROOT / "LOG_FORMAT.md"
START, END = "<!-- phrases:start -->", "<!-- phrases:end -->"

LOG_CALL = re.compile(r"\b(?:addLogLine|logAction|logEvent|logConsolidated)\(")
TRIGGER_CALL = re.compile(r"\bpushTrigger\(|\btriggerName:\s*")
# Phrases built in a variable first, then logged
BUILT = re.compile(r"\b(?:base|baseName|notation|newLogText|costNote|endLine|text)\s*=(?!=)\s*")
# Strings the patterns above also catch that never reach the log
NOT_LOGGED = {"hand", "hero", "opp", "export-output", "resume-log-input", "Custom action notation:"}
STRING_START = "'\"`"


def read_string(src, i):
    """Return (text, index after it) for the JS string literal starting at i."""
    quote, j, out = src[i], i + 1, []
    while src[j] != quote:
        if src[j] == "\\":
            out.append(src[j + 1])
            j += 2
        elif quote == "`" and src.startswith("${", j):
            k = skip_braces(src, j + 1)
            out.append(src[j:k])
            j = k
        else:
            out.append(src[j])
            j += 1
    return "".join(out), j + 1


def skip_braces(src, i):
    """Index after the block whose opening brace is at i."""
    depth = 0
    while True:
        if src[i] in STRING_START:
            i = read_string(src, i)[1]
            continue
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        i += 1
        if depth == 0:
            return i


def strings_in_expression(src, i):
    """String literals in the expression at i, up to its closing , ; or bracket."""
    found, depth = [], 0
    while True:
        ch = src[i]
        if ch in STRING_START:
            text, i = read_string(src, i)
            found.append(text)
            continue
        if depth == 0 and ch in ",;)}\n":
            return found
        depth += {"(": 1, "[": 1, "{": 1, ")": -1, "]": -1, "}": -1}.get(ch, 0)
        i += 1


def collect(src, pattern):
    phrases = set()
    for m in pattern.finditer(src):
        phrases.update(strings_in_expression(src, m.end()))
    return sorted((p for p in phrases if p not in NOT_LOGGED and re.search(r"[A-Za-z]", p)), key=lambda p: (p.lower(), p))


def script_part(html):
    """The app's own code, without the card tables' comments and page markup."""
    start = html.index("const PHASES =")
    return re.sub(r"^\s*//.*$", "", html[start:html.rindex("</script>")], flags=re.M)


def build(doc, src):
    log = collect(src, LOG_CALL) + [""] + collect(src, BUILT)
    triggers = collect(src, TRIGGER_CALL)
    body = "\n".join(["### Log text", "", "```", *log, "```", "",
                      "### Trigger names", "", "```", *triggers, "```"])
    fingerprint = hashlib.sha256(body.encode()).hexdigest()[:12]
    head, rest = doc.split(START)
    tail = rest.split(END)[1]
    head = re.sub(r"(\*\*Phrase fingerprint:\*\* `)[^`]*", rf"\g<1>{fingerprint}", head)
    return f"{head}{START}\n{body}\n{END}{tail}"


def main():
    doc = DOC.read_text(encoding="utf-8")
    new = build(doc, script_part(APP.read_text(encoding="utf-8")))
    if new == doc:
        print("LOG_FORMAT.md is up to date.")
        return 0
    if "--check" in sys.argv[1:]:
        print("LOG_FORMAT.md is out of date. Run: python3 tools/log_format.py")
        return 1
    DOC.write_text(new, encoding="utf-8")
    print("LOG_FORMAT.md updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
