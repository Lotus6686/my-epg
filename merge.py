import urllib.request
import gzip
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

def get_xml_root(url):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'TiviMate/4.7.0'})
        with urllib.request.urlopen(req, timeout=45) as response:
            data = response.read()
            if url.endswith('.gz') or data[:2] == b'\x1f\x8b':
                data = gzip.decompress(data)
            return ET.fromstring(data)
    except Exception as e:
        print(f"Warning: Failed to fetch {url} - {e}")
        return None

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

if root1 is None and root2 is None:
    raise RuntimeError("Both EPG sources failed to download!")

now_str = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S +0000")
merged_root = ET.Element("tv", {
    "date": now_str,
    "generator-info-name": "Universal-Israel-EPG"
})

added_channels = set()
channels_elements = []
programmes_elements = []

if root1 is not None:
    for elem in root1:
        if elem.tag == 'channel':
            cid = elem.get('id')
            if cid in allowed_channels_url1 and cid not in added_channels:
                channels_elements.append(elem)
                added_channels.add(cid)
        elif elem.tag == 'programme':
            if elem.get('channel') in allowed_channels_url1:
                programmes_elements.append(elem)

if root2 is not None:
    for elem in root2:
        if elem.tag == 'channel':
            cid = elem.get('id')
            if cid not in added_channels:
                channels_elements.append(elem)
                added_channels.add(cid)
        elif elem.tag == 'programme':
            if elem.get('channel') not in allowed_channels_url1:
                programmes_elements.append(elem)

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

print(f"Done! Merged {len(channels_elements)} channels and {len(programmes_elements)} programmes.")
