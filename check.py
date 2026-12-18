import json
import os
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

URL = "https://scenecinemas.com/english/d5"
TOKEN = os.environ["TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
FILE = "seen.json"

html = requests.get(URL, timeout=20, headers={"User-Agent": "Mozilla/5.0"}).text
soup = BeautifulSoup(html, "html.parser")

movies = {}
for a in soup.select('a[href*="/movie-details/"]'):
    name = a.get("title") or a.get_text(strip=True)
    if name:
        movies[a["href"]] = name

print("لقيت", len(movies), "فيلم")

if not movies:
    sys.exit("مفيش أفلام اتقرأت")

if os.path.exists(FILE):
    with open(FILE, encoding="utf-8") as f:
        seen = set(json.load(f))
else:
    seen = None

# On the first run (no seen.json) we only save the list, without notifying.
if seen is not None:
    for href in movies.keys() - seen:
        requests.get(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            params={
                "chat_id": CHAT_ID,
                "text": f"فيلم جديد نزل:\n{movies[href]}\n{urljoin(URL, href)}",
            },
            timeout=20,
        )

with open(FILE, "w", encoding="utf-8") as f:
    json.dump(sorted((seen or set()) | set(movies)), f, ensure_ascii=False)
