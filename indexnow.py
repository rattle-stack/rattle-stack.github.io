"""Tell IndexNow search engines which public pages exist or changed.

Reads both live sitemaps and submits their URLs with the public key served at
the site root. Run it by hand after a deploy: python3 indexnow.py
"""
import json
import sys
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

from build import BASE, INDEXNOW_KEY, REGISTRY

HOST = "rattle-stack.github.io"
AGENT = {"User-Agent": "rattlestack-indexnow"}


def locations(sitemap):
    with urlopen(Request(sitemap, headers=AGENT), timeout=20) as response:
        tree = ET.fromstring(response.read())
    return [node.text for node in tree.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]


def main():
    key_url = f"{BASE}{INDEXNOW_KEY}.txt"
    with urlopen(Request(key_url, headers=AGENT), timeout=20) as response:
        if response.read().decode().strip() != INDEXNOW_KEY:
            raise SystemExit("The live key file does not match this checkout. Deploy first.")
    urls = sorted(set(locations(BASE + "sitemap.xml") + locations(REGISTRY + "sitemap.xml")))
    if not urls or any(not url.startswith(BASE) for url in urls):
        raise SystemExit("Unexpected sitemap contents")
    urls += [BASE + "llms.txt", REGISTRY + "llms.txt", REGISTRY + "llms-full.txt"]
    body = json.dumps({"host": HOST, "key": INDEXNOW_KEY, "keyLocation": key_url, "urlList": urls}).encode()
    request = Request("https://api.indexnow.org/indexnow", data=body,
                      headers={**AGENT, "Content-Type": "application/json; charset=utf-8"})
    with urlopen(request, timeout=30) as response:
        print(f"Submitted {len(urls)} URLs, HTTP {response.status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
