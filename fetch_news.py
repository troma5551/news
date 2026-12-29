"""يجلب الأخبار من مصادر RSS ويحفظها في news.json"""
import json, re, sys, html, urllib.request, urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

# أضف المصادر أو احذفها هنا: (القسم، اسم المصدر، رابط RSS)
SUM = "أخبار السومرية نيوز"
BASE = "https://www.alsumaria.tv/Rss/"
FEEDS = [
    ("آخر الأخبار", SUM, BASE + "iraq-latest-news/ar"),
    ("سياسة", SUM, BASE + "News/ar/1/سياسة"),
    ("أمن", SUM, BASE + "News/ar/16/أمن"),
    ("اقتصاد", SUM, BASE + "News/ar/4/اقتصاد"),
    ("محليات", SUM, BASE + "News/ar/48/محليات"),
    ("رياضة", SUM, BASE + "News/ar/5/رياضة"),
    ("أمن", "شفق نيوز", "https://shafaq.com/rss/ar/أمـن"),
    ("تقارير", "شفق نيوز", "https://shafaq.com/rss/ar/تقارير-وتحليلات"),
]

PROVINCES = {
    "بغداد": [], "البصرة": [], "نينوى": ["الموصل"], "أربيل": ["اربيل"], "النجف": [],
    "كربلاء": [], "بابل": ["الحلة"], "ذي قار": ["الناصرية"], "ديالى": ["بعقوبة"],
    "الأنبار": ["الانبار", "الرمادي", "الفلوجة"], "كركوك": [], "ميسان": ["العمارة"],
    "المثنى": ["السماوة"], "القادسية": ["الديوانية"], "صلاح الدين": ["تكريت", "سامراء"],
    "واسط": ["الكوت"], "دهوك": [], "السليمانية": [], "حلبجة": [],
}
IRAQ = ["العراق", "عراقي", "كوردستان", "كردستان"] + list(PROVINCES) + [n for v in PROVINCES.values() for n in v]

def has(text, word):
    return re.search(r"(?<!\w)[وفبلك]{0,2}" + word, text) is not None

def parse(data, category, source):
    out = []
    for item in list(ET.fromstring(data).iter("item"))[:30]:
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
        both = title + " " + text
        if category != "محليات" and not any(has(both, w) for w in IRAQ):
            continue
        places = [p for p, alt in PROVINCES.items() if any(has(both, w) for w in [p] + alt)]
        out.append(dict(places=places, summary=summary, category=category, source=source, title=title, link=link, time=time))
    return out

def main():
    items = []
    for category, source, url in FEEDS:
        try:
            req = urllib.request.Request(urllib.parse.quote(url, safe=":/?=&%"), headers={"User-Agent": "Mozilla/5.0 (news-page)"})
            with urllib.request.urlopen(req, timeout=20) as r:
                found = parse(r.read(), category, source)
            print(source, len(found))
            items += found
        except Exception as e:
            print("تعذّر:", source, e)
    if not items:
        sys.exit("لم يصل أي خبر؛ تبقى النسخة السابقة")
    items = list({i["link"]: i for i in reversed(items)}.values())
    items.sort(key=lambda i: i["time"], reverse=True)
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump({"updated": datetime.now(timezone.utc).isoformat(), "items": items}, f, ensure_ascii=False)

if __name__ == "__main__":
    main()
