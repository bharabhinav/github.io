#!/usr/bin/env python3
"""
Simple site asset mirrorer: downloads CSS/JS/images/fonts referenced
in a page and rewrites the HTML to point to local copies.

Usage: python3 scripts/mirror_assets.py https://www.abhinavbhargava.com/ .
"""
import os
import re
import sys
import errno
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ASSET_EXTS = (".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".ttf", ".eot", ".ico", ".otf")

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; mirrorer/1.0)"}


def safe_makedirs(path):
    try:
        os.makedirs(path, exist_ok=True)
    except OSError as e:
        if e.errno != errno.EEXIST:
            raise


def download_url(url, local_path):
    try:
        req = Request(url, headers=HEADERS)
        with urlopen(req, timeout=20) as r:
            data = r.read()
        safe_makedirs(os.path.dirname(local_path))
        with open(local_path, "wb") as f:
            f.write(data)
        print("saved:", url, "→", local_path)
        return True
    except Exception as e:
        print("failed to download", url, "—", e)
        return False


def make_local_path(base_dir, parsed_url):
    # keep hostname for cross-host assets
    host = parsed_url.hostname or ""
    path = parsed_url.path or "/"
    if path.endswith("/"):
        filename = "index"
    else:
        filename = os.path.basename(path)
    dir_part = os.path.dirname(path).lstrip("/")
    if host:
        local_dir = os.path.join(base_dir, host, dir_part)
    else:
        local_dir = os.path.join(base_dir, dir_part)
    local_path = os.path.join(local_dir, filename)
    return local_path


def main():
    if len(sys.argv) < 3:
        print("usage: mirror_assets.py <url> <output_dir>")
        sys.exit(1)
    url = sys.argv[1]
    outdir = sys.argv[2]
    safe_makedirs(outdir)

    req = Request(url, headers=HEADERS)
    with urlopen(req, timeout=20) as r:
        html = r.read().decode("utf-8", errors="replace")

    # find candidate asset URLs in src/href and url() in CSS
    candidates = set()
    for m in re.finditer(r'(?:src|href)=["\']([^"\']+)["\']', html, flags=re.I):
        candidates.add(m.group(1))
    for m in re.finditer(r'url\(["\']?([^"\')]+)["\']?\)', html, flags=re.I):
        candidates.add(m.group(1))

    # filter by extensions or absolute URLs
    assets = []
    for c in candidates:
        parsed = urlparse(c)
        path = parsed.path or ""
        if any(path.lower().endswith(ext) for ext in ASSET_EXTS) or parsed.scheme in ("http", "https"):
            assets.append(c)

    assets = sorted(set(assets))
    print(f"found {len(assets)} assets to consider")

    mapping = {}
    for a in assets:
        abs_url = urljoin(url, a)
        p = urlparse(abs_url)
        local_path = make_local_path(outdir, p)
        # keep extension if missing
        if not os.path.splitext(local_path)[1] and p.path.endswith("/"):
            local_path = local_path + ".html"
        # ensure local_path is inside outdir
        if not os.path.abspath(local_path).startswith(os.path.abspath(outdir)):
            local_path = os.path.join(outdir, os.path.basename(local_path))
        ok = download_url(abs_url, local_path)
        if ok:
            rel = os.path.relpath(local_path, outdir)
            mapping[a] = rel.replace('\\\\','/')
            mapping[abs_url] = rel.replace('\\\\','/')

    # replace occurrences in HTML (longest keys first)
    for orig in sorted(mapping.keys(), key=lambda s: -len(s)):
        html = html.replace(orig, mapping[orig])

    index_out = os.path.join(outdir, "index.html")
    with open(index_out, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", index_out)


if __name__ == "__main__":
    main()
