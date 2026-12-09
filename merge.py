import os
import urllib.request
import gzip
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta

def get_xml_root(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'TiviMate/5.1.6'})
        with urllib.request.urlopen(req, timeout=45) as response:
            data = response.read()
            if url.endswith('.gz') or data[:2] == b'\x1f\x8b':
                data = gzip.decompress(data)
            return ET.fromstring(data)
    except Exception as e:
        print(f"Warning: Failed to fetch {url} - {e}")
        return None

def load_existing_xml(filepath="Israel.xml.gz"):
    if not os.path.exists(filepath):
        return None
    try:
        with gzip.open(filepath, "rb") as f:
            return ET.fromstring(f.read())
    except Exception as e:
        print(f"Warning: Failed to load existing cache {filepath} - {e}")
        return None

def is_programme_valid(stop_str, cutoff_dt):
    if not stop_str:
        return True
    try:
        if len(stop_str) >= 19 and ('+' in stop_str or '-' in stop_str):
            dt = datetime.strptime(stop_str[:20].strip(), "%Y%m%d%H%M%S %z")
        else:
            dt = datetime.strptime(stop_str[:14], "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)
        return dt >= cutoff_dt
    except Exception:
        return True

url1 = "http://bethoven.af-stream.com:8080/epg.xml.gz"
url2 = "https://www.open-epg.com/files/israel.xml.gz"

allowed_channels_url1 = {
    "animal-planet-il-hd", "nature-channel-il-hd", "yes-natgeo-wild-il-hd",
    "yes-natgeo-il-hd", "discovery-hd-il", "history-il", "travel-channel-il",
    "yes-travel-channel-il", "9-kanal-hd-il", "channel10-il-hd", "11-kanal-il",
    "12-kanal-il", "13-kanal-il", "14-kanal-il", "i24-il", "16-kanal-il-hd",
    "home-plus-il", "the-design-channel-il-hd", "good-life-il", "vacation-channel-il-hd",
    "game-show-il-hd", "yes-reality-channel-il-hd", "classic-comedy-channel-il-hd",
    "channel24-il-hd", "humor-channel-il-hd", "humor-channel2-il-hd", "e-il",
    "beautyz-il-hd", "tlc-il-hd", "food-network-il", "foody-il-hd",
    "the-food-channel-il", "health-il", "entertainment-il", "hot-real-il-hd",
    "hot3-hd-il", "hot-comedy-central-il-hd", "hot-hbo-il", "hot-zone-hd-il",
    "hot-mind-il-hd", "hot-8-il-hd", "hot-cinema1-il", "hot-cinema2-il",
    "hot-cinema3-il", "hot-cinema4-il", "hot-cinema5-il", "cinema-family-il-hd",
    "hot-romantic-cinema-il-hd", "hot-israeli-cinema-il-hd", "hot-senior-il-hd",
    "sport1-hd-il", "sport2-hd-il", "sport3-hd-il", "sport4-hd-il", "sport5-hd-il",
    "yes-sport5-plus-il-hd", "sport5-gold-il", "sport5-plus-live-hd-il",
    "sport5-stars-il-hd", "sport5-max-il-hd", "one-hd-il", "one2-hd-il",
    "one-doco-il-hd", "sport6-il-hd", "eurosport1-il-hd", "eurosport2-il-hd",
    "baby-il", "luli-il", "hop-childhood-il", "hop-il-hd", "disney-jr-il",
    "nick-jr-il", "junior-il", "zoom-toon-il-hd", "yes-disney-il-hd",
    "yes-nickelodeon-il", "zoom-il", "teennick-il", "kan23-il", "music-il-hd",
    "freetv-music-channel-il-hd", "freetv-lifestyle-il-hd", "freetv-movies-savri-il-hd",
    "freetv-eretz-nehederet-il-hd", "freetv-series-drama-il-hd",
    "freetv-series-comedy-il-hd", "freetv-series-comedy2-il-hd",
    "freetv-series-global-il-hd", "freetv-movies-10-stars-il-hd",
    "freetv-movies-action-il-hd", "freetv-movies-comedy-il-hd",
    "freetv-movies-drama-il-hd", "freetv-movies-romantic-il-hd",
    "freetv-movies-feel-good-il-hd", "freetv-movies-thriller-il-hd",
    "freetv-movies-horror-il-hd", "freetv-movies-family-il-hd",
    "freetv-movies-israeli-il-hd", "yes-docu-il-hd", "yes-movies-action-hd-il",
    "yes-movies-comedy-il", "yes-movies-drama-il-hd", "yes-movies-kids-hd-il",
    "yes-action-hd-il", "yes-comedy-hd-il", "yes-drama-hd-il", "yes-israel-il",
    "yes-plus-dark-il-hd", "yes-plus-love-il-hd", "yes-plus-cinema-il-hd",
    "yes-plus-diamonds-il-hd", "global-action-channel-il-hd",
    "global-action-channel2-il-hd", "viva-il", "viva-plus-il", "viva-vintage-il",
    "viva-premium-il-hd", "vamos-il-hd", "turkish-dramas-plus-il",
    "turkish-dramas2-il-hd", "turkish-dramas3-il-hd", "yamtihoni-il",
    "yam-tichoni-plus-hd", "mediterranean-movie-channel-il-hd",
    "mediterranean-movie-channel2-il-hd", "indian-series-il-hd",
    "indian-series2-il-hd", "hot-bollywood-il", "bollywood-classic-il-hd"
}

root1 = get_xml_root(url1)
root2 = get_xml_root(url2)
cached_root = load_existing_xml("Israel.xml.gz")

if root1 is None and root2 is None:
    raise RuntimeError("Both EPG sources failed to download!")

now_utc = datetime.now(timezone.utc)
now_str = now_utc.strftime("%Y%m%d%H%M%S +0000")

cutoff_url1 = now_utc - timedelta(days=7)
cutoff_url2 = now_utc - timedelta(hours=2)

merged_root = ET.Element("tv", {
    "date": now_str,
    "generator-info-name": "Universal-Israel-EPG"
})

added_channels = set()
url1_added_channels = set()
channels_elements = []
programmes_map = {}

# 1. טעינת היסטוריית תוכניות מהמטמון עבור מקור 1 (עד 7 ימים אחורה)
if cached_root is not None:
    for elem in cached_root:
        if elem.tag == 'programme':
            cid = elem.get('channel')
            if cid in allowed_channels_url1 and is_programme_valid(elem.get('stop'), cutoff_url1):
                key = (cid, elem.get('start', ''))
                programmes_map[key] = elem

# 2. עיבוד מקור 1 (ערוצים נבחרים בלבד)
if root1 is not None:
    for elem in root1:
        if elem.tag == 'channel':
            cid = elem.get('id')
            if cid in allowed_channels_url1 and cid not in added_channels:
                channels_elements.append(elem)
                added_channels.add(cid)
                url1_added_channels.add(cid)
        elif elem.tag == 'programme':
            cid = elem.get('channel')
            if cid in allowed_channels_url1 and is_programme_valid(elem.get('stop'), cutoff_url1):
                key = (cid, elem.get('start', ''))
                programmes_map[key] = elem

# 3. גיבוי הגדרות ערוצים מהמטמון אם מקור 1 נכשל
if root1 is None and cached_root is not None:
    for elem in cached_root:
        if elem.tag == 'channel':
            cid = elem.get('id')
            if cid in allowed_channels_url1 and cid not in added_channels:
                channels_elements.append(elem)
                added_channels.add(cid)
                url1_added_channels.add(cid)

# 4. עיבוד מקור 2 (מלא)
if root2 is not None:
    for elem in root2:
        if elem.tag == 'channel':
            cid = elem.get('id')
            if cid not in added_channels:
                channels_elements.append(elem)
                added_channels.add(cid)
        elif elem.tag == 'programme':
            cid = elem.get('channel')
            if cid not in url1_added_channels and is_programme_valid(elem.get('stop'), cutoff_url2):
                key = (cid, elem.get('start', ''))
                programmes_map[key] = elem

programmes_elements = list(programmes_map.values())

if len(channels_elements) < 10 or len(programmes_elements) < 100:
    raise RuntimeError(f"Validation failed: Too few items ({len(channels_elements)} channels, {len(programmes_elements)} programmes). Aborting overwrite.")

programmes_elements.sort(key=lambda x: (x.get('channel', ''), x.get('start', '')))

for ch in channels_elements:
    merged_root.append(ch)
for pr in programmes_elements:
    merged_root.append(pr)

xml_bytes = ET.tostring(merged_root, encoding="utf-8", xml_declaration=True)

with open("Israel.xml", "wb") as f:
    f.write(xml_bytes)

with gzip.open("Israel.xml.gz", "wb") as f:
    f.write(xml_bytes)

print(f"Done! Merged {len(channels_elements)} channels (from url1/cache: {len(url1_added_channels)}) and {len(programmes_elements)} programmes.")
