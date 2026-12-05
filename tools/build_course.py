#!/usr/bin/env python3
"""Build the video course landing page and episode pages.

Run after tools/build_seo.py:
    python3 tools/build_course.py
"""
from __future__ import annotations

import json
from pathlib import Path

import build_seo as S

ROOT = S.ROOT
BASE = S.BASE
COURSE_DIR = ROOT / "kurs"
COURSE_DIR.mkdir(exist_ok=True)

EPISODES = [
    {
        "num": 1,
        "title": "Osnove i definicije",
        "category": "Osnove i definicije",
        "count": 26,
        "duration": "13:12",
        "iso": "PT13M12S",
        "desc": "Osnovni pojmovi, propisi i odgovornosti. Šta je bespilotni vazduhoplov, ko je operater i šta kaže Pravilnik.",
        "takeaways": [
            "Bespilotni vazduhoplov je vazduhoplov bez posade; njime se upravlja daljinski ili autonomno.",
            "Operater je odgovoran za let, dokumentaciju i bezbednost.",
            "Pravilnik o bespilotnim vazduhoplovima je osnovni propis; proveri i zakone, uredbe i AIP.",
        ],
    },
    {
        "num": 2,
        "title": "Klase i rejoni",
        "category": "Klase i rejoni",
        "count": 31,
        "duration": "12:48",
        "iso": "PT12M48S",
        "desc": "Kategorije 1–4, rejoni I–IV, klase 1–3 i gde sme koji dron. Kada treba odobrenje, a kada ne.",
        "takeaways": [
            "Kategorija i rejon određuju uslove leta.",
            "Klase 1 i 2 lete u rejonima I–IV bez prethodnog odobrenja Direktorata.",
            "Klasa 3 u rejonima III i IV traži prethodno odobrenje; LYR-8 Beograd je poseban režim.",
        ],
    },
    {
        "num": 3,
        "title": "Evidencija i održavanje",
        "category": "Evidencija i održavanje",
        "count": 8,
        "duration": "04:13",
        "iso": "PT4M13S",
        "desc": "Evidencija letova, održavanje i dokumentacija. Šta se čuva i šta se prijavljuje.",
        "takeaways": [
            "Vodi evidenciju letova i čuvaj dokumentaciju.",
            "Održavanje i ispravnost sistema deo su odgovornosti operatera.",
            "Događaj koji ugrozi bezbednost prijavljuje se Direktoratu.",
        ],
    },
    {
        "num": 4,
        "title": "Aerodromi i vazdušni prostor",
        "category": "Aerodromi i vazdušni prostor",
        "count": 39,
        "duration": "19:07",
        "iso": "PT19M7S",
        "desc": "Aerodromi, krugovi od 5 km i 1,5 km, CTR zone, AIP, NOTAM, alokacija i prekid leta.",
        "takeaways": [
            "Proveri AIP i NOTAM pre svakog leta.",
            "Blizina aerodroma znači 5 km ili 1,5 km od ARP, zavisno od pravila.",
            "Alokacija vazdušnog prostora i odobrenja traže se pre leta, ne posle.",
        ],
    },
    {
        "num": 5,
        "title": "Bezbednost i zabrane",
        "category": "Bezbednost i zabrane",
        "count": 15,
        "duration": "08:13",
        "iso": "PT8M13S",
        "desc": "Bezbednost i zabrane: ljudi, objekti, VLOS, noć, teret i opasne radnje.",
        "takeaways": [
            "Horizontalna udaljenost od ljudi po pravilu je najmanje 30 m.",
            "Letenje iznad ljudi i bliže od 500 m od ključnih objekata traži posebno odobrenje.",
            "VLOS, dnevno svetlo i zabrana prevoza ljudi, životinja i opasne robe.",
        ],
    },
    {
        "num": 6,
        "title": "Odobrenja i dokumentacija",
        "category": "Odobrenja i dokumentacija",
        "count": 12,
        "duration": "07:29",
        "iso": "PT7M29S",
        "desc": "Rokovi, obrasci, osiguranje i prijava događaja. Kako izgleda zahtev za odobrenje.",
        "takeaways": [
            "Zahtev se po pravilu podnosi najkasnije 15 dana pre leta.",
            "Odobrenje može da pokrije jedan let ili seriju do 30 dana.",
            "Uz zahtev ide važeća polisa osiguranja; događaj se prijavljuje u roku od 72 sata.",
        ],
    },
    {
        "num": 7,
        "title": "Operater i odgovornosti",
        "category": "Operater i odgovornosti",
        "count": 11,
        "duration": "06:07",
        "iso": "PT6M7S",
        "desc": "Ko može biti operater, šta mora da proveri pre leta i kako odgovara za bezbednost.",
        "takeaways": [
            "Operater mora biti zdravstveno sposoban i pripremljen za let.",
            "Pre leta proveri sistem, gorivo ili baterije, teret i prepreke.",
            "Alkohol, psihoaktivne supstance i nepažnja isključuju bezbedno upravljanje.",
        ],
    },
]

for ep in EPISODES:
    n = ep["num"]
    ep["video"] = f"assets/video/ep{n:02d}.mp4"
    ep["poster"] = f"assets/video/posters/ep{n:02d}.webp"
    ep["captions"] = f"assets/video/transcripts/ep{n:02d}.vtt"
    ep["page"] = f"kurs/{n:02d}.html"
    ep["canonical"] = f"{BASE}/kurs/{n:02d}.html"
    ep["questions"] = [q for q in S.QUESTIONS if q["category"] == ep["category"]]
    ep["anchor"] = S.slugify(ep["category"])

COURSE_TITLE = "Kurs za ispit o dronovima"
COURSE_DESC = "Sedam video epizoda o pravilima letenja dronova u Srbiji: 142 pitanja, tačni odgovori i objašnjenja."
COURSE_URL = f"{BASE}/kurs.html"


def course_schema() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Course",
        "name": COURSE_TITLE,
        "description": COURSE_DESC,
        "url": COURSE_URL,
        "inLanguage": "sr",
        "isAccessibleForFree": True,
        "provider": {"@type": "Organization", "name": "Rejon", "url": BASE},
        "hasCourseInstance": {
            "@type": "CourseInstance",
            "courseMode": "online",
            "courseWorkload": "PT72M",
        },
        "hasPart": [
            {
                "@type": "VideoObject",
                "name": f"Epizoda {ep['num']}: {ep['title']}",
                "url": ep["canonical"],
                "duration": ep["iso"],
            }
            for ep in EPISODES
        ],
    }


def video_schema(ep: dict) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "VideoObject",
        "name": f"Epizoda {ep['num']}: {ep['title']}",
        "description": ep["desc"],
        "thumbnailUrl": [f"{BASE}/{ep['poster']}"],
        "uploadDate": "2026-12-05",
        "duration": ep["iso"],
        "contentUrl": f"{BASE}/{ep['video']}",
        "embedUrl": ep["canonical"],
        "inLanguage": "sr",
        "publisher": {"@type": "Organization", "name": "Rejon", "url": BASE},
        "isPartOf": {"@type": "Course", "name": COURSE_TITLE, "url": COURSE_URL},
    }


def cards_html() -> str:
    out = []
    for i, ep in enumerate(EPISODES):
        active = " is-active" if i == 0 else ""
        out.append(
            f'<a class="course-card{active}" href="{ep["page"]}" data-episode="{ep["num"]}">'
            f'<div class="course-card-media"><img src="{ep["poster"]}" alt="Epizoda {ep["num"]}: {S.esc(ep["title"])}" loading="lazy" width="1280" height="720">'
            f'<span class="course-card-play" aria-hidden="true"><span>▶</span></span></div>'
            f'<div class="course-card-body"><span class="badge teal">Epizoda {ep["num"]}</span>'
            f'<h3>{S.esc(ep["title"])}</h3><p>{S.esc(ep["desc"])}</p>'
            f'<div class="course-card-foot"><span>{ep["count"]} pitanja</span><span>{ep["duration"]}</span></div></div></a>'
        )
    return "".join(out)


def landing_page() -> str:
    course_json = json.dumps(
        [
            {
                "num": ep["num"],
                "title": ep["title"],
                "desc": ep["desc"],
                "video": ep["video"],
                "poster": ep["poster"],
                "captions": ep["captions"],
                "page": ep["page"],
                "duration": ep["duration"],
                "count": ep["count"],
            }
            for ep in EPISODES
        ],
        ensure_ascii=False,
    )
    crumbs = S.breadcrumb_json([("Rejon", f"{BASE}/"), ("Kurs", COURSE_URL)])
    extra_head = (
        '<link rel="stylesheet" href="assets/course.css">\n'
        f'<meta property="og:image" content="{BASE}/assets/video/posters/ep01.webp">'
    )
    return f"""{S.head("Video kurs za ispit o dronovima | Rejon", COURSE_DESC, COURSE_URL, [course_schema(), crumbs], prefix="", extra_head=extra_head)}
<body>
{S.header("", "course")}
<main class="wrap course-shell">
  <nav class="crumbs" aria-label="Putanja"><a href="index.html">Rejon</a><span>/</span><span>Kurs</span></nav>
  <header class="course-hero">
    <span class="badge teal">Video kurs</span>
    <h1>Kurs za ispit o dronovima.</h1>
    <p class="lede">Sedam epizoda. 142 pitanja. Jedan srpski glas. Od osnova i rejona do aerodroma, odobrenja i odgovornosti operatera.</p>
    <div class="course-facts" aria-label="O kursu">
      <div class="course-fact"><strong>7</strong><span>epizoda</span></div>
      <div class="course-fact"><strong>142</strong><span>pitanja</span></div>
      <div class="course-fact"><strong>~72</strong><span>minuta</span></div>
      <div class="course-fact"><strong>sr</strong><span>srpski glas</span></div>
    </div>
  </header>

  <section class="course-player-block" id="player" aria-labelledby="courseNowTitle">
    <div class="course-player">
      <video id="coursePlayer" controls preload="metadata" playsinline poster="assets/video/posters/ep01.webp" width="1280" height="720">
        <source src="assets/video/ep01.mp4" type="video/mp4">
        <track kind="captions" src="assets/video/transcripts/ep01.vtt" srclang="sr" label="Srpski" default>
        <p>Pregledač ne podržava video. <a href="assets/video/ep01.mp4">Preuzmi epizodu</a>.</p>
      </video>
    </div>
    <div class="course-now">
      <span class="badge teal" id="courseNowMeta">Epizoda 1 · 13:12</span>
      <h2 id="courseNowTitle">Osnove i definicije</h2>
      <p id="courseNowDesc">{S.esc(EPISODES[0]["desc"])}</p>
      <div class="course-now-actions">
        <a class="btn btn-quiet" id="courseEpisodeLink" href="kurs/01.html">Stranica epizode</a>
        <button class="btn btn-primary" type="button" id="courseNext">Sledeća epizoda</button>
      </div>
    </div>
  </section>

  <section class="course-gallery" aria-labelledby="galleryTitle">
    <div class="course-gallery-head">
      <h2 id="galleryTitle">Sve epizode</h2>
      <p>Izaberi epizodu. Plejer ostaje na istoj stranici, a svaka epizoda ima i svoju stranicu sa pitanjima.</p>
    </div>
    <div class="course-grid">{cards_html()}</div>
  </section>

  <section class="course-info">
    <div>
      <h2>Šta dobijaš</h2>
      <ul>
        <li>142 pitanja sa tačnim odgovorima i kratkim objašnjenjima.</li>
        <li>Tumačenje propisa, rejona, aerodroma i bezbednosnih pravila.</li>
        <li>Transkripte i titlove za svaku epizodu.</li>
        <li>Linkove ka pitanjima iz svake oblasti.</li>
      </ul>
    </div>
    <div>
      <h2>Izvori i napomena</h2>
      <p>Sadržaj je pripremljen prema pitanjima sa sajta i javno dostupnim izvorima: Pravilnik o bespilotnim vazduhoplovima, CAD, SMATSA AIP i KMZ izdanje 11.10.2021.</p>
      <p>Glas je generisan Gemini TTS modelom. Kurs je informativni prikaz, nije zamena za važeće propise, AIP, NOTAM ili odobrenje.</p>
    </div>
  </section>
</main>
{S.footer("")}
<script type="application/json" id="courseData">{course_json}</script>
<script src="assets/course.js" defer></script>
</body>
</html>"""


def episode_page(ep: dict, prev_ep: dict | None, next_ep: dict | None) -> str:
    n = ep["num"]
    title = f"Epizoda {n}: {ep['title']} | Video kurs | Rejon"
    desc = f"{ep['desc']} Gledaj video epizodu i otvori pitanja iz oblasti."
    extra_head = (
        '<link rel="stylesheet" href="../assets/course.css">\n'
        f'<meta property="og:image" content="{BASE}/{ep["poster"]}">'
    )
    crumbs = S.breadcrumb_json([
        ("Rejon", f"{BASE}/"),
        ("Kurs", COURSE_URL),
        (f"Epizoda {n}", ep["canonical"]),
    ])
    questions = "".join(
        f'<a href="../pitanja/{q["id"]:03d}.html"><b>{q["id"]:03d}</b><span>{S.esc(S.shorten(q["prompt"], 92))}</span></a>'
        for q in ep["questions"]
    )
    takeaways = "".join(f"<li>{S.esc(t)}</li>" for t in ep["takeaways"])
    prev_link = (
        f'<a href="{prev_ep["page"].split("/")[-1]}"><span>Prethodna epizoda</span><strong>{prev_ep["num"]}. {S.esc(prev_ep["title"])}</strong></a>'
        if prev_ep else "<div></div>"
    )
    next_link = (
        f'<a class="next" href="{next_ep["page"].split("/")[-1]}"><span>Sledeća epizoda</span><strong>{next_ep["num"]}. {S.esc(next_ep["title"])}</strong></a>'
        if next_ep else "<div></div>"
    )
    return f"""{S.head(title, desc, ep["canonical"], [video_schema(ep), crumbs], prefix="../", extra_head=extra_head)}
<body>
{S.header("../", "course")}
<main class="wrap course-shell episode-shell">
  <nav class="crumbs" aria-label="Putanja"><a href="../index.html">Rejon</a><span>/</span><a href="../kurs.html">Kurs</a><span>/</span><span>Epizoda {n}</span></nav>
  <header class="episode-head">
    <span class="badge teal">Epizoda {n}</span>
    <h1>{S.esc(ep["title"])}</h1>
    <p class="lede">{S.esc(ep["desc"])}</p>
    <div class="episode-meta"><span>{ep["count"]} pitanja</span><span>{ep["duration"]}</span><span>srpski</span></div>
  </header>
  <div class="episode-video">
    <video controls preload="metadata" playsinline poster="../{ep["poster"]}" width="1280" height="720">
      <source src="../{ep["video"]}" type="video/mp4">
      <track kind="captions" src="../{ep["captions"]}" srclang="sr" label="Srpski" default>
      <p>Pregledač ne podržava video. <a href="../{ep["video"]}">Preuzmi epizodu</a>.</p>
    </video>
  </div>
  <div class="episode-grid">
    <section class="episode-summary">
      <h2>O epizodi</h2>
      <p>{S.esc(ep["desc"])}</p>
      <h3>Ključne poruke</h3>
      <ul>{takeaways}</ul>
      <p><a href="../pitanja/index.html#{ep["anchor"]}">Sva pitanja iz oblasti „{S.esc(ep["category"])}“</a></p>
    </section>
    <aside class="episode-side">
      <h2>Pitanja iz epizode</h2>
      <div class="episode-questions">{questions}</div>
    </aside>
  </div>
  <nav class="episode-nav" aria-label="Epizode">{prev_link}{next_link}</nav>
</main>
{S.footer("../")}
</body>
</html>"""


def main() -> None:
    S.write(ROOT / "kurs.html", landing_page())
    for i, ep in enumerate(EPISODES):
        prev_ep = EPISODES[i - 1] if i > 0 else None
        next_ep = EPISODES[i + 1] if i < len(EPISODES) - 1 else None
        S.write(COURSE_DIR / f"{ep['num']:02d}.html", episode_page(ep, prev_ep, next_ep))
    S.write(
        COURSE_DIR / "index.html",
        f"""<!doctype html><html lang="sr"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=../kurs.html"><link rel="canonical" href="{COURSE_URL}"><title>Kurs | Rejon</title></head><body><p><a href="../kurs.html">Otvori kurs</a></p></body></html>""",
    )
    print("Wrote kurs.html and 7 episode pages.")


if __name__ == "__main__":
    main()
