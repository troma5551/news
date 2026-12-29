"""يجلب الأخبار من مصادر RSS ويحفظها في news.json"""
import json, re, sys, html, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# أضف المصادر أو احذفها هنا: (القسم، اسم المصدر، رابط RSS)
FEEDS = [
    ("العالم", "BBC عربي", "https://feeds.bbci.co.uk/arabic/rss.xml"),
    ("العالم", "فرانس 24", "https://www.france24.com/ar/rss"),
    ("التقنية", "البوابة العربية للأخبار التقنية", "https://aitnews.com/feed/"),
    ("التقنية", "عالم التقنية", "https://www.tech-wd.com/wd/feed/"),
    ("لينكس", "It's FOSS", "https://itsfoss.com/feed/"),
    ("لينكس", "Phoronix", "https://www.phoronix.com/rss.php"),
    ("الأمن", "The Hacker News", "https://feeds.feedburner.com/TheHackersNews"),
    ("الأمن", "BleepingComputer", "https://www.bleepingcomputer.com/feed/"),
]

def parse(data, category, source):
    out = []
    for item in list(ET.fromstring(data).iter("item"))[:15]:
        title = html.unescape((item.findtext("title") or "").strip())
        link = (item.findtext("link") or "").strip()
        if not title or not re.match(r"https?://", link):
            continue
        try:
            time = parsedate_to_datetime(item.findtext("pubDate")).astimezone(timezone.utc).isoformat()
        except (TypeError, ValueError):
            time = ""
        text = re.sub(r"<[^>]+>", " ", item.findtext("description") or "")
        text = " ".join(html.unescape(text).split())
        summary = text[:300].rsplit(" ", 1)[0] + "…" if len(text) > 300 else text
        out.append(dict(summary=summary, category=category, source=source, title=title, link=link, time=time))
    return out

def main():
    items = []
    for category, source, url in FEEDS:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news-page)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                found = parse(r.read(), category, source)
            print(source, len(found))
            items += found
        except Exception as e:
            print("تعذّر:", source, e)
    if not items:
        sys.exit("لم يصل أي خبر؛ تبقى النسخة السابقة")
    items.sort(key=lambda i: i["time"], reverse=True)
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.now(timezone.utc).isoformat(), "items": items}, f, ensure_ascii=False)

if __name__ == "__main__":
    main()
