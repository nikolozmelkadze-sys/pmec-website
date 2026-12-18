#!/usr/bin/env python3
"""Generate en/index.html from index.html.

The Georgian page (index.html) is the source. The English page is a copy
with English text shown by default, its own title, description, canonical
and social tags, and asset paths one folder up. Run after every edit to
index.html:  python3 tools/build_en.py
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://nikolozmelkadze-sys.github.io/pmec-website/"

TITLE = "PMP Exam Prep in Tbilisi | 35-Hour Course &amp; Mentoring | PMEC"
DESC = ("PMP exam prep in Tbilisi: a 35-hour course and 1:1 mentoring with a "
        "PMI-Certified Instructor. Evening and weekend groups, plus a free eligibility check.")
SOCIAL = ("Prepare for the PMP with a 35-hour course or 1:1 mentoring led by a "
          "PMI-Certified Instructor in Tbilisi. Built for working professionals.")
KEYWORDS = ("PMP training Georgia, PMP course Tbilisi, PMP exam prep Tbilisi, "
            "PMP mentoring Georgia, project management training Tbilisi")

CHIPS = {
    "35 სასწავლო საათი": "35 training hours",
    "ინსტრუქტორის ხელმძღვანელობით": "Instructor-led",
    "საღამოსა და შაბათ-კვირის ჯგუფები": "Evening &amp; weekend groups",
    "1:1 სესიები": "1:1 sessions",
    "მოქნილი გრაფიკი": "Flexible schedule",
    "სრული მხარდაჭერა": "End-to-end support",
}
PLACEHOLDERS = {
    "მაგ. გიორგი ბერიძე": "e.g. Giorgi Beridze",
    "მაგ. პროექტის მენეჯერი": "e.g. Project Manager",
    "დამატებითი კითხვები ან ინფორმაცია...": "Any questions or details...",
}
GEORGIAN = re.compile(r"[\u10A0-\u10FF]")


def build():
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

    def one(old, new, text):
        assert text.count(old) == 1, (old[:80], text.count(old))
        return text.replace(old, new)

    e = one('<html lang="ka" class="lang-ka" data-alt="en/">',
            '<html lang="en" class="lang-en" data-alt="../">', s)

    # Head
    e = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", e, count=1)
    e = re.sub(r'<meta name="description" content="[^"]*" />',
               f'<meta name="description" content="{DESC}" />', e, count=1)
    e = re.sub(r'<meta name="keywords" content="[^"]*" />',
               f'<meta name="keywords" content="{KEYWORDS}" />', e, count=1)
    e = one(f'<link rel="canonical" href="{BASE}" />',
            f'<link rel="canonical" href="{BASE}en/" />', e)
    e = one(f'<meta property="og:url" content="{BASE}" />',
            f'<meta property="og:url" content="{BASE}en/" />', e)
    for key in ("og:title", "twitter:title"):
        e = re.sub(rf'<meta (property|name)="{key}" content="[^"]*" />',
                   lambda m: f'<meta {m.group(1)}="{key}" content="{TITLE}" />', e)
    for key in ("og:description", "twitter:description"):
        e = re.sub(rf'<meta (property|name)="{key}" content="[^"]*" />',
                   lambda m: f'<meta {m.group(1)}="{key}" content="{SOCIAL}" />', e)
    e = one('<meta property="og:locale" content="ka_GE" />',
            '<meta property="og:locale" content="en_GB" />', e)
    e = one('<meta property="og:locale:alternate" content="en_GB" />',
            '<meta property="og:locale:alternate" content="ka_GE" />', e)
    e = e.replace('"inLanguage": "ka"', '"inLanguage": "en"')

    # Asset paths one level up
    for name in ("logo.svg", "landscape.svg", "trainer.jpg", "logo-monogram.svg",
                 "logo.png", "blog-pmp-eligibility-georgia.html"):
        e = e.replace(f'src="{name}"', f'src="../{name}"').replace(f'href="{name}"', f'href="../{name}"')
    e = e.replace('url("landscape.svg")', 'url("../landscape.svg")')

    # Elements that carry data-ka / data-en: show the English text
    e = re.sub(r'(data-ka="([^"]*)" data-en="([^"]*)"[^>]*>)(\s*)\2',
               lambda m: m.group(1) + m.group(4) + m.group(3), e)
    e = e.replace("PMI-ის სერტიფიცირებული ინსტრუქტორი &nbsp;·&nbsp; თბილისი, საქართველო</span>\n      </div>",
                  "Led by a PMI-Certified Instructor &nbsp;·&nbsp; Tbilisi, Georgia</span>\n      </div>", 1)
    e = e.replace('<span class="flag">&#127468;&#127463;</span> <span id="lang-label">English</span>',
                  '<span class="flag">&#127468;&#127466;</span> <span id="lang-label">ქართული</span>', 1)

    # Chips, form labels, placeholders, buttons, footnotes
    for ka, en in CHIPS.items():
        e = e.replace(f'<div class="dot"></div> {ka}</div>', f'<div class="dot"></div> {en}</div>')
    e = re.sub(r'<label class="wf-label">[^<]*?(?: / ([^<*]+?))?\s*(<span class="wf-req">\*</span>)?'
               r'(?:<span class="wf-en">([^<]+)</span>)?</label>',
               lambda m: '<label class="wf-label">' + (m.group(3) or m.group(1) or "").strip()
               + (" " + m.group(2) if m.group(2) else "") + "</label>", e)
    for ka, en in PLACEHOLDERS.items():
        e = e.replace(f'placeholder="{ka}"', f'placeholder="{en}"')
    e = re.sub(r'>\s*[\u10A0-\u10FF][^<&]*?&nbsp;<span style="opacity:0\.7;font-weight:400;font-size:0\.85em;">([^<]+)</span>\s*<',
               r">\1<", e)
    e = re.sub(r'>([\u10A0-\u10FF][^<·]*) · ([A-Za-z][^<]*)</p>', r">\2</p>", e)

    # JSON-LD must still parse
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', e, re.S):
        json.loads(block)

    os.makedirs(os.path.join(ROOT, "en"), exist_ok=True)
    open(os.path.join(ROOT, "en", "index.html"), "w", encoding="utf-8").write(e)
    return e


if __name__ == "__main__":
    build()
    print("en/index.html written")
