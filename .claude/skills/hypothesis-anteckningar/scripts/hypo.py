#!/usr/bin/env python3
"""Hämta och svara på Ludvigs Hypothesis-anteckningar.

Token: läses från miljövariabeln HYPOTHESIS_TOKEN om den finns. Annars skickas
anropet utan token och miljöns nätverksproxy lägger in den (sparad som
nätverkshemlighet för api.hypothes.is). Token får aldrig skrivas i repot.

Exempel:
  python3 hypo.py profil
  python3 hypo.py senaste --antal 10
  python3 hypo.py idag
  python3 hypo.py dag 2026-12-17
  python3 hypo.py sok "omxs30"
  python3 hypo.py url "https://www.ft.com/content/..."
  python3 hypo.py exportera --fil anteckningar.json
  python3 hypo.py svara <annotation-id> --text "..."   # postar ett svar (fråga Ludvig först)
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

API = "https://api.hypothes.is/api"
USER = "acct:claesludvig@hypothes.is"
GRUPP_ANTECKNINGAR = "qb9VrA5Y"


def anrop(path, params=None, data=None, method="GET"):
    url = f"{API}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    headers = {"Accept": "application/vnd.hypothesis.v1+json"}
    tok = os.environ.get("HYPOTHESIS_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok.strip()}"
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def sok(**params):
    """Hämtar alla träffar (paginerat med search_after)."""
    params = {"user": USER, "limit": 200, "sort": "created", "order": "asc", **params}
    rader = []
    while True:
        d = anrop("/search", params)
        rader += d["rows"]
        if len(d["rows"]) < params["limit"]:
            return rader
        params["search_after"] = d["rows"][-1]["created"]


def citat(r):
    for t in r.get("target", []):
        for s in t.get("selector", []):
            if s.get("type") == "TextQuoteSelector":
                return s.get("exact")
    return None


def visa(rader):
    for r in rader:
        titel = (r.get("document", {}).get("title") or [""])[0]
        print("=" * 70)
        print(f"id: {r['id']}  |  {r['created'][:16].replace('T', ' ')} UTC  |  grupp: {r.get('group')}")
        print(f"artikel: {titel}\nurl: {r.get('uri')}")
        if r.get("references"):
            print(f"svar på: {r['references'][-1]}")
        q = citat(r)
        if q:
            print(f"\nCITAT:\n> {q}")
        print(f"\nKOMMENTAR:\n{r.get('text') or '(endast markering)'}")
        if r.get("tags"):
            print(f"taggar: {', '.join(r['tags'])}")
    print("=" * 70)
    print(f"{len(rader)} anteckningar")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("profil")
    s = sub.add_parser("senaste"); s.add_argument("--antal", type=int, default=10)
    sub.add_parser("idag")
    s = sub.add_parser("dag"); s.add_argument("datum")
    s = sub.add_parser("sok"); s.add_argument("fras")
    s = sub.add_parser("url"); s.add_argument("adress")
    s = sub.add_parser("exportera"); s.add_argument("--fil", default="-")
    s = sub.add_parser("svara"); s.add_argument("id"); s.add_argument("--text", required=True)
    a = p.parse_args()

    if a.cmd == "profil":
        print(json.dumps(anrop("/profile"), ensure_ascii=False, indent=2))
    elif a.cmd == "senaste":
        visa(list(reversed(anrop("/search", {"user": USER, "limit": a.antal, "sort": "created", "order": "desc"})["rows"])))
    elif a.cmd in ("idag", "dag"):
        datum = dt.date.today().isoformat() if a.cmd == "idag" else a.datum
        visa([r for r in sok() if r["created"][:10] == datum])
    elif a.cmd == "sok":
        visa(sok(any=a.fras))
    elif a.cmd == "url":
        visa(sok(uri=a.adress))
    elif a.cmd == "exportera":
        rader = sok()
        out = json.dumps(rader, ensure_ascii=False, indent=2)
        if a.fil == "-":
            print(out)
        else:
            open(a.fil, "w").write(out)
            print(f"{len(rader)} anteckningar sparade i {a.fil}", file=sys.stderr)
    elif a.cmd == "svara":
        org = anrop(f"/annotations/{a.id}")
        refs = (org.get("references") or []) + [org["id"]]
        svar = anrop("/annotations", data={
            "uri": org["uri"], "group": org["group"], "references": refs,
            "text": a.text, "permissions": org.get("permissions"),
        }, method="POST")
        print(f"Svar postat: {svar['id']}  ({svar['links'].get('incontext', '')})")


if __name__ == "__main__":
    main()
