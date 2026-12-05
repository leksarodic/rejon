#!/usr/bin/env python3
"""Build static SEO pages for every question.

Run from the dron folder:
    python3 tools/build_seo.py

The question database is dron/questions.json. Configuration is dron/site.config.json.
"""
from __future__ import annotations

import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INLINE_CSS = (ROOT / "assets" / "site.css").read_text(encoding="utf-8").replace("@import url('fonts/fonts.css');", "@import url('../assets/fonts/fonts.css');")
QUESTIONS = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
CONFIG = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
BASE = CONFIG["baseUrl"].rstrip("/")
COMMENTS = CONFIG.get("comments", {})

CATEGORY_ORDER = [
    "Osnove i definicije",
    "Klase i rejoni",
    "Evidencija i održavanje",
    "Aerodromi i vazdušni prostor",
    "Bezbednost i zabrane",
    "Odobrenja i dokumentacija",
    "Operater i odgovornosti",
]

REF_NAMES = {
    "1": "Zakon o vazdušnom saobraćaju",
    "2": "Pravilnik o bespilotnim vazduhoplovima",
    "3": "Uredba o upravljanju vazdušnim prostorom",
    "4": "Pravilnik o vazduhoplovnom informisanju",
    "5": "Zakon o obaveznom osiguranju u saobraćaju",
    "6": "Uredba o snimanju iz vazduha",
    "7": "Pravilnik o letenju vazduhoplova",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or "pitanja"


def shorten(value: str, limit: int) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) <= limit:
        return value
    return value[: limit - 1].rstrip(" ,.;:") + "…"


def ref_label(ref: str) -> str:
    first = str(ref).split(",")[0].split("/")[0].strip()
    return REF_NAMES.get(first, "Referenca iz dokumenta")


def answer_text(q: dict) -> str:
    return q["options"][q["correct"]]


def question_text(q: dict) -> str:
    if q.get("type") == "combo" and q.get("statements"):
        statements = " ".join(f"{s['id']}. {s['text']}" for s in q["statements"])
        return f"{q['prompt']} {statements}"
    return q["prompt"]


def breadcrumb_json(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": url}
            for i, (name, url) in enumerate(items)
        ],
    }


def header(prefix: str, active: str) -> str:
    return f"""<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{prefix}index.html" aria-label="Rejon, početna">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 36 36" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
          <path d="M7 12.5h6.2l2.1 3.4h5.4l2.1-3.4H29"/>
          <path d="M10 12.5 7.5 10M26 12.5 28.5 10"/>
          <path d="M18 15.9v6.2"/>
          <circle cx="18" cy="25.6" r="3.1"/>
          <path d="M11 16h-3v3.5M25 16h3v3.5"/>
        </svg>
      </span>
      <span class="brand-name">Rejon<small>dron pravila i pitanja</small></span>
    </a>
    <nav class="nav" aria-label="Glavna navigacija">
      <a class="nav-btn{' active' if active == 'quiz' else ''}" href="{prefix}index.html">Kviz</a>
      <a class="nav-btn{' active' if active == 'questions' else ''}" href="{prefix}pitanja/index.html">Baza pitanja</a>
      <a class="nav-btn{' active' if active == 'course' else ''}" href="{prefix}kurs.html">Kurs</a>
      <a class="nav-btn{' active' if active == 'wiki' else ''}" href="{prefix}vodic.html">Vodič</a>
      <a class="nav-btn{' active' if active == 'map' else ''}" href="{prefix}mapa.html">Mapa</a>
      <a class="nav-btn{' active' if active == 'assistant' else ''}" href="{prefix}asistent.html">Asistent</a>
    </nav>
  </div>
</header>"""


def footer(prefix: str) -> str:
    return f"""<footer class="site-footer">
  <div class="wrap footer-inner">
    <p><strong>Mali projekat za vežbanje.</strong> Nije povezan sa Direktoratom civilnog vazduhoplovstva Republike Srbije. Pitanja su preuzeta iz javno dostupnog dokumenta; proverite važeće propise pre ispita. Tačni odgovori u izvorniku su pod slovom „a“, a u kvizu se opcije mešaju.</p>
    <div class="footer-links">
      <a href="{prefix}index.html">Kviz</a>
      <a href="{prefix}pitanja/index.html">Indeks pitanja</a>
      <a href="{prefix}kurs.html">Kurs</a>
      <a href="{prefix}vodic.html">Vodič</a>
      <a href="{prefix}mapa.html">Mapa</a>
      <a href="{prefix}asistent.html">Asistent</a>
      <a href="{prefix}o-izvoru.html">O izvoru</a>
      <a href="{prefix}komentari.html">Pravila komentara</a>
      <a href="https://cad.gov.rs/upload/Bespilotni%20vazduhoplovi/Dokumentacija/Sadrzaj%20ispita%20za%20sticanje%20%20potvrde.pdf" target="_blank" rel="noopener">Zvanični PDF</a>
    </div>
  </div>
</footer>"""


def head(title: str, description: str, canonical: str, extra_json: list[dict] | None = None, prefix: str = "", extra_head: str = "", inline_css: bool = False) -> str:
    schemas = "\n".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>'
        for s in (extra_json or [])
    )
    return f"""<!doctype html>
<html lang="sr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:locale" content="sr_RS">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Rejon">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
{extra_head}
{("<style>" + INLINE_CSS + "</style>") if inline_css else f'<link rel="stylesheet" href="{prefix}assets/site.css">'}
{schemas}
</head>"""


def question_page(q: dict, prev_q: dict | None, next_q: dict | None, similar: list[dict]) -> str:
    qid = q["id"]
    num = f"{qid:03d}"
    title_short = shorten(q["prompt"].rstrip(","), 78).rstrip(":")
    prompt_class = "xlong" if len(q["prompt"]) > 300 else "long" if len(q["prompt"]) > 160 else ""
    prompt_class_attr = f' class="{prompt_class}"' if prompt_class else ""
    correct = answer_text(q)
    is_combo = q.get("type") == "combo" and q.get("statements")
    accepted = f"Tačna kombinacija: {q.get('key', correct)}. {q['explanation']}" if is_combo else f"{correct}. {q['explanation']}"
    description = shorten(f"Pitanje {num}: {q['prompt'].rstrip(':')} Tačan odgovor i objašnjenje. {q['category']}.", 158)
    canonical = f"{BASE}/pitanja/{num}.html"
    page_title = f"Pitanje {num}: {title_short} | Rejon"
    category_url = f"{BASE}/pitanja/#{slugify(q['category'])}"

    qa_schema = {
        "@context": "https://schema.org",
        "@type": "QAPage",
        "mainEntity": {
            "@type": "Question",
            "name": q["prompt"],
            "text": question_text(q),
            "answerCount": len(q["options"]),
            "acceptedAnswer": {"@type": "Answer", "text": accepted},
            "suggestedAnswer": [
                {"@type": "Answer", "text": option_text}
                for option_text in q["options"]
                if option_text != correct
            ],
        },
    }
    crumbs = breadcrumb_json([
        ("Rejon", f"{BASE}/"),
        ("Indeks pitanja", f"{BASE}/pitanja/"),
        (f"Pitanje {num}", canonical),
    ])

    statements = ""
    if is_combo:
        statements = '<div class="statements">' + "".join(
            f'<div class="statement"><span class="letter">{esc(s["id"])}</span><p>{esc(s["text"])}</p></div>'
            for s in q["statements"]
        ) + "</div>"

    options = []
    for shown, q_option in enumerate(q["options"]):
        is_correct = shown == q["correct"]
        letter = str(shown + 1) if is_combo else chr(65 + shown)
        mark = '<span class="option-mark">tačno</span>' if is_correct else ""
        options.append(
            f'<div class="option static{" correct" if is_correct else ""}">'
            f'<span class="option-letter">{letter}</span>'
            f'<span class="option-text">{esc(q_option)}</span>{mark}</div>'
        )

    pager = []
    if prev_q:
        pager.append(
            f'<a href="{prev_q["id"]:03d}.html"><span>Prethodno pitanje</span><strong>{prev_q["id"]:03d}</strong></a>'
        )
    else:
        pager.append("<div></div>")
    if next_q:
        pager.append(
            f'<a class="next" href="{next_q["id"]:03d}.html"><span>Sledeće pitanje</span><strong>{next_q["id"]:03d}</strong></a>'
        )
    else:
        pager.append("<div></div>")

    similar_html = "".join(
        f'<a href="{s["id"]:03d}.html"><b>{s["id"]:03d}</b>{esc(shorten(s["prompt"], 92))}</a>'
        for s in similar
    )

    return f"""{head(page_title, description, canonical, [qa_schema, crumbs], prefix="../", inline_css=True)}
<body>
{header("../", "questions")}
<main class="wrap page-shell">
  <nav class="crumbs" aria-label="Putanja">
    <a href="../index.html">Rejon</a><span>/</span><a href="index.html">Indeks pitanja</a><span>/</span><span>Pitanje {num}</span>
  </nav>
  <header class="page-head">
    <div class="page-meta">
      <span class="badge teal">{esc(q['category'])}</span>
      <span class="badge">ref. {esc(q['ref'])}</span>
      {'<span class="badge orange">kombinacija</span>' if is_combo else ''}
    </div>
    <h1{prompt_class_attr}>{esc(q['prompt'])}</h1>
  </header>
  <section class="answer-block" aria-label="Ponuđeni odgovori">
    {statements}
    <div class="options">{''.join(options)}</div>
  </section>
  <p class="note-strip">Tačan odgovor je označen plavom bojom. Opcije su prikazane u nasumičnom redosledu; kod kombinovanih pitanja tvrdnje zadržavaju slova a–h.</p>
  <section class="explain-block">
    <h2>Objašnjenje</h2>
    <p>{esc(q['explanation'])}</p>
    <div class="ref-line"><span class="ref">{esc(q['ref'])}</span><span>{esc(ref_label(q['ref']))}</span></div>
  </section>
  <div class="page-actions">
    <a class="btn btn-primary" href="../index.html?q={qid}">Vežbaj ovo pitanje</a>
    <a class="btn btn-quiet" href="index.html">Sva pitanja</a>
    <a class="btn btn-quiet" href="../mapa.html">Mapa</a>
    <a class="btn btn-quiet" href="#komentari">Diskusija</a>
  </div>
  <nav class="pager" aria-label="Kretanje kroz pitanja">{''.join(pager)}</nav>
  <section class="similar">
    <h2>Još iz oblasti: {esc(q['category'])}</h2>
    <div class="similar-list">{similar_html}</div>
  </section>
  <section class="comments" id="komentari" data-comments data-term="pitanje-{num}">
    <div class="comments-head">
      <div><h2>Diskusija</h2><p>Javna rasprava o ovom pitanju, vezana za GitHub nalog.</p></div>
      <a class="small" href="../komentari.html">Pravila komentara</a>
    </div>
    <div class="comments-policy">
      <strong>Stroga pravila, bez anonimnog pristupa.</strong>
      <p>Samo prijavljeni GitHub nalozi. Bez gostujućih poruka, bez priloga i bez reklama. Moderacija se vodi na GitHub-u; neprikladne poruke prijavite GitHub-u.</p>
    </div>
    <div class="comments-toolbar">
      <label class="comment-accept"><input type="checkbox" data-comments-accept> Pročitao/la sam pravila i pristajem na GitHub diskusiju.</label>
      <button class="btn btn-quiet" type="button" data-load-comments disabled>Učitaj komentare</button>
      <span class="comments-note" data-comments-note>Komentari se učitavaju tek na klik.</span>
    </div>
    <div class="comments-holder" data-comments-holder></div>
  </section>
</main>
{footer('../')}
<script src="../assets/comments-config.js"></script>
<script src="../assets/comments.js" defer></script>
</body>
</html>"""


def build_index() -> str:
    canonical = f"{BASE}/pitanja/"
    title = "Indeks pitanja — 142 pitanja o bespilotnim vazduhoplovima | Rejon"
    description = "Indeks svih 142 pitanja za proveru znanja o bespilotnim vazduhoplovima, sa objašnjenjima, referencama i diskusijom za svako pitanje."
    groups = []
    for category in CATEGORY_ORDER:
        items = [q for q in QUESTIONS if q["category"] == category]
        if not items:
            continue
        rows = "".join(
            f'<a href="{q["id"]:03d}.html" data-text="{esc(q["prompt"].lower())}"><b>{q["id"]:03d}</b><span>{esc(q["prompt"])}</span></a>'
            for q in items
        )
        groups.append(
            f'<section class="index-group" id="{slugify(category)}"><h2>{esc(category)}</h2>'
            f'<div class="count">{len(items)} pitanja</div><div class="index-list">{rows}</div></section>'
        )
    collection_schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Indeks pitanja — Rejon",
        "description": description,
        "url": canonical,
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(QUESTIONS),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f"{BASE}/pitanja/{q['id']:03d}.html", "name": q["prompt"]}
                for i, q in enumerate(QUESTIONS)
            ],
        },
    }
    return f"""{head(title, description, canonical, [collection_schema], prefix="../", inline_css=True)}
<body>
{header("../", "questions")}
<main class="wrap index-shell">
  <header class="index-head">
    <h1>Indeks pitanja.</h1>
    <p>Svih 142 pitanja je izdvojeno na svoju stranicu: pitanje, ponuđeni odgovori, tačan odgovor, objašnjenje i referenca. Otvori pitanje i vežbaj ga ili pročitaj diskusiju.</p>
  </header>
  <div class="index-top">
    <span class="small">Pretraga radi u pregledaču. Za pretragu cele baze koristi pretragu u kvizu.</span>
    <span class="small">142 pitanja, 7 oblasti</span>
  </div>
  <input class="index-search" id="indexSearch" type="search" placeholder="Filtriraj pitanja po tekstu" aria-label="Filtriraj indeks pitanja">
  {''.join(groups)}
</main>
{footer('../')}
<script>
  const input = document.getElementById('indexSearch');
  input.addEventListener('input', () => {{
    const needle = input.value.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
    document.querySelectorAll('.index-group').forEach(group => {{
      let visible = 0;
      group.querySelectorAll('.index-list a').forEach(link => {{
        const hay = link.dataset.text.normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
        const show = !needle || hay.includes(needle);
        link.hidden = !show;
        if (show) visible++;
      }});
      group.hidden = visible === 0;
    }});
  }});
</script>
</body>
</html>"""


def build_about() -> str:
    canonical = f"{BASE}/o-izvoru.html"
    title = "O izvoru i projektu | Rejon"
    description = "Izvor pitanja, način bodovanja, legenda referenci i napomena da projekat nije povezan sa Direktoratom civilnog vazduhoplovstva."
    return f"""{head(title, description, canonical)}
<body>
{header("", "about")}
<main class="wrap policy-page">
  <h1>O izvoru i projektu.</h1>
  <p class="policy-lead">Ovo je mali, nezavisan projekat za vežbanje. Nije zvanični materijal Direktorata civilnog vazduhoplovstva i ne zamenjuje proveru znanja kod nadležnog organa.</p>
  <h2>Izvor pitanja</h2>
  <p>Pitanja su preuzeta iz dokumenta „Sadržaj ispita za sticanje potvrde za upravljanje bespilotnim vazduhoplovima“, izdanje 02, datum 01.03.2020, objavljenog na sajtu CAD-a.</p>
  <p><a href="https://cad.gov.rs/upload/Bespilotni%20vazduhoplovi/Dokumentacija/Sadrzaj%20ispita%20za%20sticanje%20%20potvrde.pdf" target="_blank" rel="noopener">Otvori zvanični PDF</a></p>
  <h2>Nezavisan projekat</h2>
  <p><strong>Napravio sam ga kao mali lični projekat i nisam povezan sa Direktoratom civilnog vazduhoplovstva Republike Srbije (CAD).</strong> CAD ga nije odobrio, podržao niti je na bilo koji način učestvovao u izradi ovog projekta. Svi zaštitni znaci i nazivi pripadaju njihovim vlasnicima.</p>
  <h2>Kako se računa tačnost</h2>
  <p>U izvornom dokumentu tačni odgovori su pod slovom <strong>a</strong>. U kvizu se ponuđeni odgovori mešaju, a tačnost se računa prema sačuvanom ključu. Kod kombinovanih pitanja prikazane su tvrdnje a–h i ponuđene kombinacije; ne treba birati pojedinačnu tvrdnju, već kombinaciju.</p>
  <h2>Legenda referenci</h2>
  <div class="legend-list">
    <div><b>1</b><span>Zakon o vazdušnom saobraćaju</span></div>
    <div><b>2</b><span>Pravilnik o bespilotnim vazduhoplovima</span></div>
    <div><b>3</b><span>Uredba o upravljanju vazdušnim prostorom</span></div>
    <div><b>4</b><span>Pravilnik o vazduhoplovnom informisanju</span></div>
    <div><b>5</b><span>Zakon o obaveznom osiguranju u saobraćaju</span></div>
    <div><b>6</b><span>Uredba o postupku za izdavanje odobrenja za snimanje iz vazduha</span></div>
    <div><b>7</b><span>Pravilnik o letenju vazduhoplova</span></div>
  </div>
  <h2>Napomena o tačnosti</h2>
  <p>Pitanja i ključ su preuzeti iz dokumenta iz 2020. Propisi se mogu promeniti. Projekat je za vežbanje i ne zamenjuje zvaničnu proveru znanja.</p>
</main>
{footer("")}
</body>
</html>"""


def build_comments_policy() -> str:
    canonical = f"{BASE}/komentari.html"
    title = "Pravila komentara | Rejon"
    description = "Stroga pravila diskusije: samo prijavljeni GitHub nalozi, bez anonimnog pristupa, bez priloga i bez reklama. Moderacija se vodi na GitHub-u."
    status = (
        "Komentari su trenutno zatvoreni dok se GitHub Discussions ne poveže."
        if not COMMENTS.get("enabled")
        else "Komentari su povezani sa GitHub Discussions. Ako se ne prikažu, potrebna je jednokratna instalacija giscus aplikacije."
    )
    return f"""{head(title, description, canonical)}
<body>
{header("", "about")}
<main class="wrap policy-page">
  <h1>Pravila komentara.</h1>
  <p class="policy-lead">Diskusija je namerno uska: javna je, ali vezana za GitHub nalog. Cilj je da se razgovor o pitanjima odvija bez anonimnog šuma i bez posebnog moderatorskog alata.</p>
  <p class="note-strip">{esc(status)}</p>
  <h2>Šta je dozvoljeno</h2>
  <ul>
    <li>Pitanja o tumačenju pitanja, propisa i objašnjenja.</li>
    <li>Konkretne ispravke sa referencom na propis ili izvorni dokument.</li>
    <li>Kratka, tehnička rasprava koja pomaže drugima da razumeju gradivo.</li>
  </ul>
  <h2>Šta nije dozvoljeno</h2>
  <ul>
    <li>Anonimne ili gostujuće poruke. Komentar može poslati samo prijavljeni GitHub korisnik.</li>
    <li>Prilozi, datoteke, lični podaci, adrese, brojevi telefona i drugi osetljivi podaci.</li>
    <li>Reklame, prodaja, affiliate linkovi, političke kampanje i spam.</li>
    <li>Uvrede, pretnje, diskriminacija, objavljivanje tuđih podataka i sadržaj koji nije vezan za pitanje.</li>
    <li>Traženje ili objavljivanje kompletnih rešenja ispita na način koji podstiče prepisivanje.</li>
  </ul>
  <h2>Moderacija</h2>
  <p>Komentari se ne čuvaju u ovom projektu. Čuvaju se kao GitHub Discussions niti, a GitHub nalog je identitet učesnika. Vlasnik repozitorijuma može zaključati nit, obrisati poruku ili blokirati nalog kroz GitHub. Prijavu zloupotrebe rešava GitHub.</p>
  <p>Zato nema posebnog admin panela, registracije na sajtu ni anonimnog komentarisanja. Ako ne želiš da koristiš GitHub, pitanja i objašnjenja su dostupni bez komentara.</p>
  <h2>Kako se otvara diskusija</h2>
  <p>Na svakoj stranici pitanja otvori odeljak „Diskusija“ i klikni na „Učitaj komentare“. Prvi komentar pokreće GitHub nit za to pitanje. Giscus se učitava tek na klik, pa se treća strana ne poziva bez tvoje odluke.</p>
  <p><a href="{esc('https://github.com/' + COMMENTS.get('repo', 'leksarodic/rejon') + '/discussions')}" target="_blank" rel="noopener">Otvori GitHub Discussions</a></p>
</main>
{footer("")}
</body>
</html>"""


def build_wiki_page() -> str:
    canonical = f"{BASE}/vodic.html"
    title = "Dronovi u Srbiji i EU: pravila, 250 g, registracija i kontakti | Rejon"
    description = "Mali vodič kroz srpska pravila za dronove i putovanje u EU: 250 g, kategorije, upis, 100/120 m, kontakti CAD-a, EASA pravila i promene od 1. marta 2027."
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": "Da li mi treba registracija za dron ispod 250 g?",
                "acceptedAnswer": {"@type": "Answer", "text": "Do 1. marta 2027. dron lakši od 250 g koji ne prelazi 19 m/s i ne može da prenese više od 80 J kinetičke energije je van Pravilnika i nema upis. Od 1. marta 2027. operater se registruje i kada je dron lakši od 250 g ako ima kameru ili senzor koji prikuplja podatke o ličnosti."},
            },
            {
                "@type": "Question",
                "name": "Koliko je maksimalna visina leta dronom u Srbiji?",
                "acceptedAnswer": {"@type": "Answer", "text": "Do 1. marta 2027. osnovna granica je 100 m iznad tla bez prethodnog odobrenja i alokacije. Od 1. marta 2027. osnovna granica je 120 m; iznad toga potrebna je alokacija vazdušnog prostora."},
            },
            {
                "@type": "Question",
                "name": "Kada počinju da se primenjuju nova pravila za dronove?",
                "acceptedAnswer": {"@type": "Answer", "text": "Pravilnik o pravilima i procedurama za operacije sistema bespilotnih vazduhoplova (117/2025, sa izmenama 43/2026 i 82/2026) i Uredba o geografskim zonama (69/2026) primenjuju se od 1. marta 2027."},
            },
            {
                "@type": "Question",
                "name": "Kome da se obratim za odobrenje leta drona?",
                "acceptedAnswer": {"@type": "Answer", "text": "Za odobrenja i UAS pitanja koristi flight-permissions@cad.gov.rs ili telefone +381 11 292 7016, 292 7019 i 292 7047, radnim danima 07:30–15:30. Opšti kontakt Direktorata je dgca@cad.gov.rs, +381 11 292 7000."},
            },
            {
                "@type": "Question",
                "name": "Šta mi treba za let dronom u EU?",
                "acceptedAnswer": {"@type": "Answer", "text": "U EASA prostoru važe evropska pravila: registracija operatera, vidljiv ID na dronu, remote ID gde je propisan, 120 m, VLOS i provera geo-zona. Kao nerezident registruješ se kod nacionalne vazduhoplovne vlasti prve EASA države u kojoj letiš; ta registracija važi i u drugim EASA državama."},
            },
            {
                "@type": "Question",
                "name": "Šta da radim ako dron ugrožava vazduhoplov ili ljude?",
                "acceptedAnswer": {"@type": "Answer", "text": "Prekini let, udalji dron od ljudi i vazduhoplova i pozovi 112. Ako si u blizini aerodroma, obavesti aerodromsku službu ili kontrolu letenja. Direktorat nije hitna služba."},
            },
        ],
    }
    return f"""{head(title, description, canonical, [faq], prefix="")}
<body>
{header("", "wiki")}
<main class="wrap wiki-shell">
  <header class="wiki-head">
    <div class="wiki-meta"><span class="badge teal">Mali vodič</span><span>Provereno 3. decembra 2026.</span><span>Nije pravni savet</span></div>
    <h1>Dronovi po srpskom pravu, bez lutanja.</h1>
    <p>Kratak pregled za letače: kontakti, pravilo ispod 250 g, kategorije, upis, osnovna ograničenja i šta se menja od 1. marta 2027. Na dnu su zvanični izvori.</p>
  </header>
  <div class="wiki-layout">
    <aside class="wiki-toc" aria-label="Sadržaj vodiča">
      <h2>Sadržaj</h2>
      <a href="#kontakti">Kontakti i hitno</a>
      <a href="#ispod-250">Ispod 250 g</a>
      <a href="#trenutno">Pravila do 2027.</a>
      <a href="#upis">Kada se dron upisuje</a>
      <a href="#let">Osnovna pravila leta</a>
      <a href="#od-2027">Šta važi od 2027.</a>
      <a href="#zone-2027">Geo-zone od 2027.</a>
      <a href="#eu">Putovanje u EU</a>
      <a href="#izvori">Izvori</a>
    </aside>
    <article class="wiki">
      <section id="kontakti">
        <h2>Kontakti i hitno</h2>
        <p>Direktorat civilnog vazduhoplovstva Republike Srbije (CAD) je nadležni organ za UAS pitanja, odobrenja, registraciju i proveru znanja. Za letačka odobrenja koristi poseban kontakt.</p>
        <div class="contact-grid">
          <div class="contact-block">
            <h3>Direktorat civilnog vazduhoplovstva</h3>
            <p>Skadarska 23, 11000 Beograd<br>
            Tel: <a href="tel:+381112927000">+381 11 292 7000</a><br>
            E-mail: <a href="mailto:dgca@cad.gov.rs">dgca@cad.gov.rs</a><br>
            <a href="https://cad.gov.rs" target="_blank" rel="noopener">cad.gov.rs</a></p>
          </div>
          <div class="contact-block">
            <h3>Odobrenja leta i UAS</h3>
            <p>E-mail: <a href="mailto:flight-permissions@cad.gov.rs">flight-permissions@cad.gov.rs</a><br>
            Tel: <a href="tel:+381112927016">+381 11 292 7016</a>, <a href="tel:+381112927019">292 7019</a>, <a href="tel:+381112927047">292 7047</a><br>
            Radno vreme: radni dani 07:30–15:30<br>
            <a href="https://cad.gov.rs/strana/34981/Contacts-and-Working-Hours" target="_blank" rel="noopener">Kontakt i radno vreme</a></p>
          </div>
        </div>
        <div class="emergency-strip" aria-label="Hitni brojevi">
          <a href="tel:112"><strong>112</strong><span>jedinstveni hitni broj</span></a>
          <a href="tel:192"><strong>192</strong><span>policija</span></a>
          <a href="tel:193"><strong>193</strong><span>vatrogasci</span></a>
          <a href="tel:194"><strong>194</strong><span>hitna pomoć</span></a>
        </div>
        <div class="callout warn">
          <strong>CAD nije hitna služba.</strong>
          <p>Ako dron ugrožava vazduhoplov, ljude ili imovinu: prekini let, udalji dron i pozovi 112. Ako si u blizini aerodroma, obavesti aerodromsku službu ili kontrolu letenja. Ne čekaj e-mail.</p>
        </div>
        <p>Za prijavu događaja koristi CAD; ako je opasnost u toku, prvo 112. Strani operatori prema CAD FAQ-u treba da traže odobrenje leta bez obzira na masu drona; registracija drona nije potrebna.</p>
      </section>

      <section id="ispod-250">
        <h2>Ispod 250 g</h2>
        <div class="callout">
          <strong>Do 1. marta 2027: tri uslova, ne samo masa.</strong>
          <p>Dron je van Pravilnika o bespilotnim vazduhoplovima ako istovremeno ima MTOM manju od 250 g, maksimalnu brzinu do 19 m/s i kinetičku energiju do 80 J. Tada nema kategoriju ni upis u Evidenciju vazduhoplova.</p>
        </div>
        <p>Ako bilo koji od ta tri uslova nije ispunjen, dron ulazi u najmanje kategoriju 1 (MTOM do 0,9 kg). To ne znači automatski upis: kod kategorija 1 i 2 upis je obavezan samo za posebne letove.</p>
        <div class="callout">
          <strong>Od 1. marta 2027: kamera menja računicu.</strong>
          <p>Operater se registruje ako dron u otvorenoj kategoriji ima MTOM 250 g ili više, ako udarom može da prenese više od 80 J, <em>ili</em> ako je opremljen senzorom koji može da prikuplja podatke o ličnosti. Zato 249 g sa kamerom više nije automatski „bez registracije“.</p>
        </div>
        <p>Registracija operatera nije isto što i registracija samog drona. Proveri koji tačno postupak važi za tvoj dron i nameru leta.</p>
      </section>

      <section id="trenutno">
        <h2>Pravila do 1. marta 2027.</h2>
        <p>Do tada se primenjuje Pravilnik o bespilotnim vazduhoplovima („Sl. glasnik RS“, br. 1/20). Kategorije su vezane za maksimalnu masu na poletanju (MTOM), ne za operativnu masu.</p>
        <table class="wiki-table">
          <thead><tr><th>Kategorija</th><th>MTOM</th><th>Upis u Evidenciju</th></tr></thead>
          <tbody>
            <tr><td><strong>1</strong></td><td>manje od 0,9 kg</td><td>samo za posebne letove</td></tr>
            <tr><td><strong>2</strong></td><td>0,9 do manje od 4 kg</td><td>samo za posebne letove</td></tr>
            <tr><td><strong>3</strong></td><td>4 do manje od 25 kg</td><td>uvek</td></tr>
            <tr><td><strong>4</strong></td><td>25 do 150 kg</td><td>uvek</td></tr>
          </tbody>
        </table>
        <p>Dron lakši od 250 g koji ispunjava sva tri uslova iz prethodnog odeljka ne ulazi u ovu tabelu. Ako ne ispunjava, svrstava se najmanje u kategoriju 1.</p>
      </section>

      <section id="upis">
        <h2>Kada se dron upisuje</h2>
        <p>Kategorije 3 i 4 upisuju se u Evidenciju koju vodi Direktorat. Kategorije 1 i 2 upisuju se kada se koriste za neki od posebnih letova:</p>
        <ul>
          <li>iznad 100 m iznad tla;</li>
          <li>u blizini aerodroma ili helidroma;</li>
          <li>na horizontalnoj udaljenosti većoj od 500 m od operatera;</li>
          <li>iznad ili u blizini ljudi;</li>
          <li>u uslovno zabranjenoj zoni;</li>
          <li>noću;</li>
          <li>sa spoljnim teretom ili uz izbacivanje predmeta i tečnosti.</li>
        </ul>
        <p>Uz zahtev se, prema Pravilniku, traže i dokaz o vlasništvu, uputstvo proizvođača, tehnička dokumentacija za kategoriju 4 i polisa osiguranja od odgovornosti prema trećim licima. Proveri aktuelni obrazac pre podnošenja.</p>
      </section>

      <section id="let">
        <h2>Osnovna pravila leta</h2>
        <p>Ovo su najčešće granice iz važećeg Pravilnika. Detalji i izuzeci zavise od kategorije, rejona i odobrenja.</p>
        <table class="wiki-table">
          <thead><tr><th>Pitanje</th><th>Osnovno pravilo do 2027.</th></tr></thead>
          <tbody>
            <tr><td><strong>Visina</strong></td><td>do 100 m iznad tla bez prethodnog odobrenja i alokacije; iznad toga odobrenje Direktorata i alokacija</td></tr>
            <tr><td><strong>Udaljenost od operatera</strong></td><td>do 500 m; više samo uz odobrenje Direktorata i procenu rizika</td></tr>
            <tr><td><strong>Ljudi</strong></td><td>najmanje 30 m horizontalno; iznad ljudi samo uz odobrenje Direktorata</td></tr>
            <tr><td><strong>Vidljivost</strong></td><td>stalno u vidnom polju operatera (VLOS), bez optičkih ili elektronskih pomagala; naočare i sočiva se ne računaju</td></tr>
            <tr><td><strong>Aerodromi</strong></td><td>u granicama aerodroma uz odobrenje operatera aerodroma; u blizini (5 km ili 1,5 km od ARP) uz odobrenje i alokaciju</td></tr>
            <tr><td><strong>Noć</strong></td><td>uz prethodno odobrenje Direktorata</td></tr>
            <tr><td><strong>Zabrane</strong></td><td>bez prevoza ljudi, životinja i opasne robe; bez izbacivanja predmeta/tečnosti bez odobrenja; bez više dronova istovremeno ili upravljanja iz objekta u pokretu</td></tr>
          </tbody>
        </table>
        <p>Posebna pravila važe za uslovno zabranjene zone, vojne i mešovite aerodrome, državnu granicu i objekte državnih organa. Za konkretan let proveri AIP, NOTAM, mapu i aktuelne uslove.</p>
      </section>

      <section id="od-2027">
        <h2>Šta važi od 1. marta 2027.</h2>
        <p>Novi Pravilnik o pravilima i procedurama za operacije sistema bespilotnih vazduhoplova (117/2025, sa izmenama 43/2026 i 82/2026) preuzima EU okvir i uvodi otvorenu kategoriju A1, A2 i A3, klase C0–C4 i registraciju operatera. Primena je odložena na <strong>1. mart 2027.</strong></p>
        <ul>
          <li>Osnovna visina u otvorenoj kategoriji je do <strong>120 m</strong> iznad najbliže tačke tla; iznad toga ide alokacija vazdušnog prostora.</li>
          <li>Registracija operatera je obavezna za dron MTOM 250 g ili više, za udar iznad 80 J i za dron sa senzorom koji prikuplja podatke o ličnosti (kamera).</li>
          <li>Za posebnu ili sertifikovanu kategoriju registracija je obavezna bez obzira na masu.</li>
          <li>U geografskim zonama može se tražiti aktiviran sistem daljinske identifikacije i odobrenje.</li>
          <li>Za letove izvan otvorene kategorije traži se operativna procena rizika, izjava ili odobrenje.</li>
        </ul>
        <div class="callout warn">
          <strong>Mapa na ovom sajtu nije mapa za 2027.</strong>
          <p>Mapa je iz KMZ izdanja 11.10.2021. i prikazuje tadašnje zone i krugove. Od 2027. primenjuju se nove geo-zone iz Uredbe 69/2026. Za let koristi zvaničnu aplikaciju, AIP i NOTAM.</p>
        </div>
      </section>

      <section id="zone-2027">
        <h2>Geo-zone od 2027.</h2>
        <p>Uredba o geografskim zonama za sisteme bespilotnih vazduhoplova (69/2026) primenjuje se od 1. marta 2027. Ovo je skraćen pregled najčešćih rastojanja; pun tekst i izuzeci su u Uredbi.</p>
        <table class="wiki-table">
          <thead><tr><th>Zona / objekat</th><th>Šta važi</th></tr></thead>
          <tbody>
            <tr><td><strong>Aerodromi iz Priloga 1</strong></td><td>3 km od svake ivice osnovne poletno-sletne staze; ostali aerodromi 1,5 km. U otvorenoj kategoriji izuzetak do 30 m visine i najmanje 1 km od ivice staze.</td></tr>
            <tr><td><strong>Državna granica</strong></td><td>300 m unutar teritorije; let samo uz odobrenje CAD-a, prethodnu saglasnost MUP-a i aktiviranu daljinsku identifikaciju.</td></tr>
            <tr><td><strong>Administrativna linija sa Kosovom i Metohijom</strong></td><td>5 km; odobrenje Ministarstva odbrane, obaveštenje policiji najkasnije 48 h pre leta i daljinska identifikacija.</td></tr>
            <tr><td><strong>Vojni i policijski objekti</strong></td><td>500 m od objekata i jedinica, 1 km od poligona; odobrenje nadležnog organa.</td></tr>
            <tr><td><strong>Državni objekti</strong></td><td>500 m od Narodne skupštine, Vlade i Generalnog sekretarijata predsednika; 150 m od ministarstava, sudova, tužilaštava, ambasada i zatvora.</td></tr>
            <tr><td><strong>Stambene zgrade i kuće</strong></td><td>najmanje 15 m horizontalno i 50 m iznad objekta, uz izuzetke za poletanje/sletanje, saglasnost vlasnika ili C0 dron bez kamere i mikrofona.</td></tr>
            <tr><td><strong>Auto-putevi i magistralne pruge</strong></td><td>pojas od 20 m; prelet je dozvoljen pod uslovima za A1/A2, na najmanje 20 m iznad puta/pruge i uz VLOS.</td></tr>
            <tr><td><strong>Industrija, struja i voda</strong></td><td>100 m od industrijskih, elektroenergetskih i objekata vodovoda; 500 m od objekata sa eksplozivnim, otrovnim ili zapaljivim materijama.</td></tr>
            <tr><td><strong>Zaštićena priroda</strong></td><td>zabrana iznad zaštićenih područja I stepena; od 1. februara do 15. jula zabrana bliže od 500 m od gnezdilišta strogo zaštićenih ptica grabljivica.</td></tr>
          </tbody>
        </table>
      </section>

      <section id="eu">
        <h2>Putovanje u EU i inostranstvo</h2>
        <p>Kada pređeš granicu, letiš po pravilima države u kojoj se let odvija. U EU/EASA prostoru važi evropski okvir za dronove; srpska pravila i registracija nisu automatski zamena za njega.</p>
        <h3>EASA prostor</h3>
        <p>EASA pravila primenjuju se u 27 država EU i na Islandu, u Lihtenštajnu, Norveškoj i Švajcarskoj. Registracija operatera iz države prebivališta važi u celom EASA prostoru; ID mora biti vidljiv na dronu, a gde je propisano i u daljinskoj identifikaciji. Sertifikati daljinskih pilota izdati u jednoj EASA državi priznaju se u drugima.</p>
        <h3>Ako dolaziš iz Srbije</h3>
        <p>Srbija nije EASA država. Prema EASA uputstvu, nerezident se registruje kod nacionalne vazduhoplovne vlasti prve EASA države u kojoj namerava da leti. Ta registracija i sertifikat zatim važe u ostatku EASA prostora. Srpska registracija ili sertifikat se ne pretvaraju automatski u EASA dokument — proveri pre puta.</p>
        <h3>Osnovno u EU otvorenoj kategoriji</h3>
        <ul>
          <li>Leti do 120 m, u vidnom polju i ne iznad okupljenih ljudi; poštuj potkategorije A1/A2/A3 i klase C0–C4.</li>
          <li>Registracija operatera je potrebna za dron od 250 g ili više, za udar iznad 80 J ili za dron sa kamerom/senzorom za podatke o ličnosti.</li>
          <li>Proveri geo-zone i nacionalnu vazduhoplovnu vlast; neke države traže dodatnu prijavu ili dozvolu.</li>
          <li>Van EASA prostora važe nacionalna pravila; EASA ID i sertifikat nisu automatski priznati.</li>
        </ul>
        <div class="callout">
          <strong>Ne pretpostavljaj da važi srpsko pravilo.</strong>
          <p>Pre puta proveri EASA vodič, stranicu o putovanju sa dronom i nacionalnu vazduhoplovnu vlast države u koju ideš. Pravila o baterijama u avionu, osiguranju i prijavi leta mogu se razlikovati.</p>
        </div>
        <p><a href="https://www.easa.europa.eu/en/light/topics/guide-drone-operators" target="_blank" rel="noopener">EASA — Guide for drone operators</a><br>
        <a href="https://www.easa.europa.eu/en/light/topics/travelling-drones" target="_blank" rel="noopener">EASA — Travelling with drones</a></p>
      </section>

      <section id="izvori">
        <h2>Izvori i napomena</h2>
        <p>Podaci su provereni 3. decembra 2026. Propisi se menjaju; pre leta proveri zvanične izvore i svoj konkretan slučaj. Ovo nije pravni savet.</p>
        <div class="source-list">
          <a href="https://cad.gov.rs/upload/propisi/2020/Pravilnik%20o%20bespilotnim%20vazduhoplovima.pdf" target="_blank" rel="noopener">Pravilnik o bespilotnim vazduhoplovima (1/20, PDF)</a>
          <a href="https://cad.gov.rs/upload/propisi/2025/Podzakonski%20Propisi/Pravilnik_o_pravilima_i_procedurama_za_operacije_sistema_bespilotnih_vazduhoplova_117-25.pdf" target="_blank" rel="noopener">Pravilnik 117/2025 (PDF)</a>
          <a href="https://cad.gov.rs/upload/propisi/Podzakonski_propisi/2026/Uredba_o_geo_zonama.pdf" target="_blank" rel="noopener">Uredba o geografskim zonama (69/2026, PDF)</a>
          <a href="https://lexarhiva.rs/propisi/zakon-o-izmenama-i-dopunama-zakona-o-vazdusnom-saobracaju-19-2025/clan-4" target="_blank" rel="noopener">Zakon o vazdušnom saobraćaju, član 10a (19/2025)</a>
          <a href="https://cad.gov.rs/strana/23311/bespilotni-vazduhoplovi-dronovi" target="_blank" rel="noopener">CAD — bespilotni vazduhoplovi</a>
          <a href="https://cad.gov.rs/strana/34981/Contacts-and-Working-Hours" target="_blank" rel="noopener">CAD — kontakti i radno vreme</a>
          <a href="https://www.easa.europa.eu/en/light/topics/guide-drone-operators" target="_blank" rel="noopener">EASA — Guide for drone operators</a>
          <a href="https://www.easa.europa.eu/en/light/topics/travelling-drones" target="_blank" rel="noopener">EASA — Travelling with drones</a>
        </div>
        <p class="wiki-note">Ako primetiš grešku ili zastareo podatak, otvori komentar na stranici pitanja ili pošalji ispravku kroz GitHub. Za hitno stanje u vazduhu ne koristi komentare — pozovi 112.</p>
      </section>
    </article>
  </div>
</main>
{footer("")}
</body>
</html>"""


def build_assistant_page() -> str:
    canonical = f"{BASE}/asistent.html"
    title = "Lokalni asistent za pitanja o dronovima | Rejon"
    description = "Pitaj lokalnog asistenta o pravilima za dronove, 250 g, registraciji, kontaktima CAD-a, rejonima i pitanjima iz baze. Radi u pregledaču, bez servera."
    schema = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "Lokalni asistent — Rejon",
        "url": canonical,
        "applicationCategory": "EducationalApplication",
        "operatingSystem": "Web",
        "description": description,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RSD"},
    }
    return f"""{head(title, description, canonical, [schema], prefix="")}
<body>
{header("", "assistant")}
<main class="wrap assistant-shell">
  <header class="assistant-head">
    <div>
      <h1>Pitaj asistenta.</h1>
      <p>Odgovara iz 142 pitanja, vodiča i kontakata. Radi lokalno u pregledaču, bez servera i bez slanja upita. Može da nađe i pitanje po broju.</p>
    </div>
    <span class="assistant-status"><i></i>radi lokalno</span>
  </header>
  <div class="chat-panel">
    <div class="chat-log" id="chatLog" role="log" aria-live="polite" aria-label="Razgovor sa asistentom">
      <div class="chat-msg bot"><span class="chat-who">Asistent</span><p>Zdravo. Pitaj me o pravilima, dronovima ispod 250 g, registraciji, kontaktima, rejonima ili konkretnom pitanju iz baze. Na primer: „Šta važi ispod 250 g?“ ili „Pitanje 83“.</p></div>
    </div>
    <div class="chat-suggestions" aria-label="Predložena pitanja">
      <button type="button" data-prompt="Šta važi za dron ispod 250 g?">Ispod 250 g</button>
      <button type="button" data-prompt="Kontakt Direktorata i hitni brojevi">Kontakt CAD-a</button>
      <button type="button" data-prompt="Kada se registruje dron?">Registracija</button>
      <button type="button" data-prompt="Kolika je maksimalna visina leta?">Max visina</button>
      <button type="button" data-prompt="Šta je rejon IV?">Rejon IV</button>
      <button type="button" data-prompt="Kako da vežbam u aplikaciji?">Kako da vežbam</button>
    </div>
    <form class="chat-form" id="chatForm">
      <textarea class="chat-input" id="chatInput" rows="2" placeholder="Napiši pitanje…" aria-label="Tvoje pitanje" autocomplete="off"></textarea>
      <button class="btn btn-primary" type="submit">Pošalji</button>
    </form>
    <p class="chat-note">Lokalni asistent nije pravni savet. Za hitno stanje pozovi <a href="tel:112">112</a>. Odgovori se oslanjaju na <a href="vodic.html">vodič</a> i bazu pitanja; uvek proveri zvanične izvore.</p>
  </div>
</main>
{footer("")}
<script src="assets/assistant-data.js"></script>
<script src="assets/assistant.js"></script>
</body>
</html>"""


def build_map_page() -> str:
    canonical = f"{BASE}/mapa.html"
    title = "Mapa vazdušnog prostora — zone i aerodromi | Rejon"
    description = "Interaktivna mapa uslovno zabranjenih zona, aerodroma, krugova od 5 km i 1,5 km i CTR zona. KMZ izdanje 11.10.2021; informativni prikaz, nije zamena za AIP i NOTAM."
    schema = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": "Mapa vazdušnog prostora",
        "description": description,
        "url": canonical,
        "about": {
            "@type": "ItemList",
            "numberOfItems": 4,
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": name}
                for i, name in enumerate([
                    "LYR-8 Beograd",
                    "LYR-10 Uvac",
                    "LYR-11 Trešnjica",
                    "LYR-12 Mileševka",
                ])
            ],
        },
    }
    return f"""{head(title, description, canonical, [schema], prefix="", extra_head='<link rel="stylesheet" href="assets/vendor/leaflet/leaflet.css">')}
<body>
{header("", "map")}
<main class="wrap map-shell">
  <header class="map-head">
    <div>
      <h1>Mapa vazdušnog prostora.</h1>
      <p>Uslovno zabranjene zone, aerodromi, krugovi od 5 km i 1,5 km i CTR zone iz KMZ izdanja od 11.10.2021. Klikni na objekat za detalje ili pretraži listu.</p>
    </div>
    <div class="map-head-actions">
      <a class="btn btn-quiet" href="pitanja/index.html">Indeks pitanja</a>
      <a class="btn btn-quiet" href="https://cad.gov.rs/upload/Bespilotni%20vazduhoplovi/2021/LY_11.10.2021.kmz" target="_blank" rel="noopener">Izvor KMZ</a>
    </div>
  </header>
  <div class="map-layout">
    <aside class="map-sidebar" aria-label="Slojevi i lista objekata">
      <div class="map-sidebar-head"><h2>Slojevi</h2><button class="btn btn-quiet" type="button" id="mapFit">Ceo prikaz</button></div>
      <div class="map-tools">
        <label class="map-search">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
          <input id="mapSearch" type="search" placeholder="Pretraži zonu, aerodrom ili CTR" aria-label="Pretraži mapu">
        </label>
      </div>
      <div class="layer-list" id="layerControls"></div>
      <div class="map-list-head"><span>Objekti</span><span id="mapListCount"></span></div>
      <div class="feature-list" id="featureList"></div>
    </aside>
    <div class="map-stage">
      <div id="airspaceMap" role="application" aria-label="Interaktivna mapa vazdušnog prostora Srbije"></div>
      <div class="map-legend" aria-label="Legenda mape">
        <strong>Legenda</strong>
        <span><i class="zone"></i>uslovno zabranjena zona</span>
        <span><i class="radius5"></i>krug 5 km</span>
        <span><i class="radius15"></i>krug 1,5 km</span>
        <span><i class="ctr"></i>CTR zona</span>
        <span><i class="airport"></i>aerodrom / ARP</span>
      </div>
    </div>
  </div>
  <section class="map-note">
    <div>
      <h2>Šta je na mapi</h2>
      <p>Prikaz sadrži četiri uslovno zabranjene zone, šest krugova od 5 km, 44 kruga od 1,5 km, deset CTR zona i pedeset aerodroma ili referentnih tačaka iz KMZ izdanja. Granica Srbije je lokalna vektorska granica i uključuje Kosovo i Metohiju. Podloga je satelitski snimak Esri World Imagery; u podlozi nema zastava. Slojevi se uključuju i isključuju u panelu levo.</p>
      <ul>
        <li>LYR-8 Beograd</li>
        <li>LYR-10 Uvac</li>
        <li>LYR-11 Trešnjica</li>
        <li>LYR-12 Mileševka</li>
      </ul>
    </div>
    <div>
      <h2>Pre korišćenja</h2>
      <p>Ovo je informativni i istorijski prikaz iz KMZ fajla od 11.10.2021. Nije zamena za važeći AIP, NOTAM, kartu ili odobrenje. Pre leta proveri aktuelne podatke kod nadležnih službi.</p>
      <p><a href="https://cad.gov.rs/upload/Bespilotni%20vazduhoplovi/2021/LY_11.10.2021.kmz" target="_blank" rel="noopener">Zvanični KMZ fajl</a></p>
    </div>
  </section>
  <noscript><p class="map-nojs">Mapa zahteva JavaScript. Statička lista zona nalazi se iznad; za interaktivni prikaz uključi JavaScript.</p></noscript>
</main>
{footer("")}
<script src="assets/vendor/leaflet/leaflet.js"></script>
<script src="assets/map-data.js"></script>
<script src="assets/map.js"></script>
</body>
</html>"""


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> None:
    out = ROOT / "pitanja"
    out.mkdir(exist_ok=True)
    for index, q in enumerate(QUESTIONS):
        prev_q = QUESTIONS[index - 1] if index > 0 else None
        next_q = QUESTIONS[index + 1] if index < len(QUESTIONS) - 1 else None
        same = [item for item in QUESTIONS if item["category"] == q["category"] and item["id"] != q["id"]]
        write(out / f"{q['id']:03d}.html", question_page(q, prev_q, next_q, same[:4]))
    write(out / "index.html", build_index())
    write(ROOT / "o-izvoru.html", build_about())
    write(ROOT / "komentari.html", build_comments_policy())
    write(ROOT / "mapa.html", build_map_page())
    write(ROOT / "vodic.html", build_wiki_page())
    write(ROOT / "asistent.html", build_assistant_page())

    urls = [
        f"{BASE}/",
        f"{BASE}/pitanja/",
        f"{BASE}/kurs.html",
        f"{BASE}/vodic.html",
        f"{BASE}/asistent.html",
        f"{BASE}/mapa.html",
        f"{BASE}/o-izvoru.html",
        f"{BASE}/komentari.html",
    ] + [f"{BASE}/pitanja/{q['id']:03d}.html" for q in QUESTIONS] + [f"{BASE}/kurs/{i:02d}.html" for i in range(1, 8)]
    lastmod = "2026-12-05"
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join(f"  <url><loc>{esc(url)}</loc><lastmod>{lastmod}</lastmod></url>\n" for url in urls)
    sitemap += "</urlset>\n"
    write(ROOT / "sitemap.xml", sitemap)
    write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")

    comments_cfg = {
        "enabled": bool(COMMENTS.get("enabled")),
        "repo": COMMENTS.get("repo", ""),
        "repoId": COMMENTS.get("repoId", ""),
        "category": COMMENTS.get("category", "Q&A"),
        "categoryId": COMMENTS.get("categoryId", ""),
    }
    write(ROOT / "assets" / "comments-config.js", "window.DRON_COMMENTS = " + json.dumps(comments_cfg, ensure_ascii=False, indent=2) + ";\n")

    # Keep the SPA canonical and WebSite URL aligned with site.config.json.
    index_path = ROOT / "index.html"
    index_html = index_path.read_text(encoding="utf-8")
    index_html = index_html.replace("https://leksarodic.github.io/rejon", BASE)
    index_path.write_text(index_html, encoding="utf-8")
    print(f"Wrote {len(QUESTIONS)} question pages, index, about, policy, sitemap, robots.")


if __name__ == "__main__":
    main()
