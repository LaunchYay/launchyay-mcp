#!/usr/bin/env python3
"""Look at a product's home page the way a stranger, a chat app and a search engine get it.

Usage: python3 check_page.py URL [--json] [--links N]
URL may be a local one, such as http://localhost:3000.

It only reads (GET). It sends nothing but these requests, and needs nothing but Python 3.8+.
Exit code: 0 nothing to mend, 1 something to mend, 2 the page could not be read.
"""
import argparse
import json
import re
import struct
import sys
import time
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin, urlparse

AGENT = "Mozilla/5.0 (compatible; launch-readiness/1.0; +https://github.com/LaunchYay/launchyay-mcp)"
UNFINISHED = r"lorem ipsum|your (?:company|product|tagline) here|john doe|jane doe|acme inc|\bTODO\b|\bFIXME\b"
SKIP_TEXT = {"script", "style", "noscript", "template", "svg"}


def get(url, limit=3_000_000):
    """Return status, final address, headers, body. Status 0: no answer."""
    ask = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(ask, timeout=15) as r:
            return r.status, r.geturl(), r.headers, r.read(limit)
    except urllib.error.HTTPError as e:
        return e.code, url, e.headers, b""
    except Exception as e:  # no such host, refused, timed out
        return 0, url, {}, str(e).encode()


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta, self.rel, self.links, self.words = {}, {}, [], []
        self.title, self.h1, self.lang, self._in, self._skip = "", 0, "", None, 0

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag in SKIP_TEXT:
            self._skip += 1
        elif tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title" and not self._skip:
            self._in = "title"
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            name = (a.get("property") or a.get("name") or "").lower()
            if name:
                self.meta.setdefault(name, a.get("content", "").strip())
        elif tag == "link":
            for r in a.get("rel", "").lower().split():
                self.rel.setdefault(r, a.get("href", ""))
        elif tag == "a" and "href" in a:
            self.links.append(a["href"].strip())

    def handle_endtag(self, tag):
        if tag in SKIP_TEXT and self._skip:
            self._skip -= 1
        elif tag == "title":
            self._in = None

    def handle_data(self, data):
        if self._skip:
            return
        if self._in == "title":
            self.title += data
        else:
            self.words.append(data)


def size(b):
    """Width and height of a PNG, GIF, JPEG or WebP, else None."""
    try:
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", b[16:24])
        if b[:3] == b"GIF":
            return struct.unpack("<HH", b[6:10])
        if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
            if b[12:16] == b"VP8X":
                return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
            if b[12:16] == b"VP8L":
                n = int.from_bytes(b[21:25], "little")
                return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
            if b[12:16] == b"VP8 ":
                w, h = struct.unpack("<HH", b[26:30])
                return w & 0x3FFF, h & 0x3FFF
        if b[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(b):
                if b[i] != 0xFF:
                    i += 1
                elif 0xC0 <= b[i + 1] <= 0xCF and b[i + 1] not in (0xC4, 0xC8, 0xCC):
                    h, w = struct.unpack(">HH", b[i + 5:i + 9])
                    return w, h
                elif b[i + 1] == 0xFF or 0xD0 <= b[i + 1] <= 0xD9 or b[i + 1] == 1:
                    i += 1 if b[i + 1] == 0xFF else 2
                else:
                    i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    except struct.error:
        pass
    return None


def look(url, most):
    out = []

    def say(level, what, why):
        out.append({"level": level, "check": what, "found": why})

    start = time.time()
    status, final, headers, body = get(url)
    if status != 200:
        say("mend", "page opens", f"status {status or 'none'} {body.decode('utf8', 'replace')[:120]}".strip())
        return out, False
    say("ok", "page opens", f"{final} in {time.time() - start:.1f} s, {len(body) // 1024} KB of HTML")
    charset = headers.get_content_charset() or "utf-8"
    try:
        html = body.decode(charset, "replace")
    except LookupError:
        html = body.decode("utf-8", "replace")
    p = Page()
    p.feed(html)
    m, host = p.meta, urlparse(final).netloc
    local = re.match(r"(localhost|127\.|0\.0\.0\.0|\[::1\])", host) is not None

    # what a search engine and a chat app show
    title = " ".join(p.title.split())
    if not title:
        say("mend", "title", "none")
    elif re.search(r"^(vite|create next app|react app|home|untitled|document|index)\b", title, re.I):
        say("mend", "title", f"still a default: {title!r}")
    else:
        say("ok" if len(title) <= 65 else "look", "title", f"{len(title)} characters: {title!r}")
    d = m.get("description", "")
    if not d:
        say("mend", "description", "no meta description")
    else:
        say("ok" if 50 <= len(d) <= 170 else "look", "description", f"{len(d)} characters: {d!r}")
    pic = m.get("og:image") or m.get("og:image:url") or m.get("twitter:image")
    if not pic:
        say("mend", "share picture", "no og:image, so a shared link shows no picture")
    else:
        if not urlparse(pic).scheme:
            say("mend", "share picture address", f"og:image has to be a whole address, not {pic!r}")
        s, _, _, b = get(urljoin(final, pic))
        wh = size(b)
        if s != 200:
            say("mend", "share picture", f"{pic} answers {s or 'nothing'}")
        elif not wh:
            say("look", "share picture", f"{pic} opens, but isn't a PNG, JPEG, GIF or WebP that could be measured")
        elif wh[0] < 600 or not 1.7 <= wh[0] / wh[1] <= 2.1:
            say("look", "share picture", f"{wh[0]}x{wh[1]}; 1200x630 is shown large and uncut in most places")
        else:
            say("ok", "share picture", f"{wh[0]}x{wh[1]}, {len(b) // 1024} KB")
    if pic and m.get("twitter:card") != "summary_large_image":
        say("look", "card on X", "without twitter:card=summary_large_image the picture is shown small")

    # can it be found
    robots = f"{m.get('robots', '')} {headers.get('X-Robots-Tag', '')}".lower()
    say("mend" if "noindex" in robots else "ok", "open to search engines", "noindex is set" if "noindex" in robots else "no noindex")
    canon = p.rel.get("canonical")
    if canon and not local and urlparse(urljoin(final, canon)).netloc != host:
        say("mend", "canonical", f"points to another host: {canon}")
    elif canon and re.search(r"localhost|127\.0\.0\.1|\.vercel\.app|\.netlify\.app|\.pages\.dev", canon):
        say("mend", "canonical", f"points to a test address: {canon}")

    # what a visitor meets
    text = " ".join(" ".join(p.words).split())
    n = len(text.split())
    say("mend" if n < 40 else "ok", "text without scripts",
        f"{n} word{'' if n == 1 else 's'} in the HTML that the server sends" + (": if a script draws the rest, many readers never see it" if n < 40 else ""))
    say("ok" if p.h1 == 1 else "look", "main heading", f"{p.h1} h1")
    if "viewport" not in m:
        say("mend", "phone", "no viewport, so a phone shows the wide page made small")
    if not p.lang:
        say("look", "language", "no lang on <html>")
    if "icon" not in p.rel and get(urljoin(final, "/favicon.ico"))[0] != 200:
        say("look", "icon", "no icon for the browser tab")
    left = sorted({x.group(0) for x in re.finditer(UNFINISHED, text, re.I)})
    if left:
        say("mend", "left over from a template", ", ".join(left))
    empty = [h for h in p.links if h in ("", "#") or h.lower().startswith("javascript:")]
    if empty:
        say("look", "links to nowhere", f"{len(empty)} links have no address (fine if a script handles them)")
    for word, name in (("pric", "price"), ("privacy", "privacy"), ("terms", "terms")):
        if not any(word in h.lower() for h in p.links) and not (word == "pric" and re.search(r"\bfree\b|[$€£]\s?\d", text, re.I)):
            say("look", name, f"no link with {word!r} in it")
    if not any(h.startswith("mailto:") or re.search("contact|support|help", h, re.I) for h in p.links):
        say("look", "a way to reach you", "no mail address, contact or support link")

    # own links that lead to an error
    own = []
    for h in p.links:
        u = urldefrag(urljoin(final, h))[0]
        if u.startswith("http") and urlparse(u).netloc == host and u not in own and u != final \
                and not re.search(r"log-?out|sign-?out|delete|unsubscribe", u, re.I):
            own.append(u)
    bad = []
    for u in own[:most]:
        s = get(u, 1)[0]
        if s == 0 or s >= 400 and s not in (401, 403, 429):
            bad.append(f"{u} ({s or 'no answer'})")
    say("mend" if bad else "ok", "own links", ", ".join(bad) if bad else f"{min(len(own), most)} of {len(own)} opened, none broken")
    return out, True


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("url")
    a.add_argument("--json", action="store_true", help="print JSON")
    a.add_argument("--links", type=int, default=25, metavar="N", help="open at most N own links (25)")
    o = a.parse_args()
    url = o.url if re.match(r"https?://", o.url) else "https://" + o.url
    out, read = look(url, o.links)
    if o.json:
        print(json.dumps({"url": url, "results": out}, indent=2, ensure_ascii=False))
    else:
        for level in ("mend", "look", "ok"):
            for x in out:
                if x["level"] == level:
                    print(f"{level.upper():5} {x['check']}: {x['found']}")
    sys.exit(2 if not read else 1 if any(x["level"] == "mend" for x in out) else 0)


if __name__ == "__main__":
    main()
