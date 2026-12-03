#!/usr/bin/env python3
"""Build the local assistant knowledge base from questions.json and vodic.html.

Output: assets/assistant-data.js
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "assistant-data.js"


def clean(value: str) -> str:
    value = re.sub(r"<br\s*/?>", " ", value, flags=re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).strip()


def add(docs, seen, *, doc_id, kind, title, text, url, extra=None):
    text = clean(text)
    if not text or len(text) < 12:
        return
    key = (kind, title, text[:160])
    if key in seen:
        return
    seen.add(key)
    doc = {"id": doc_id, "kind": kind, "title": clean(title), "text": text, "url": url}
    if extra:
        doc.update(extra)
    docs.append(doc)


def main() -> None:
    questions = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
    wiki = (ROOT / "vodic.html").read_text(encoding="utf-8")
    docs = []
    seen = set()

    # Curated app-help documents.
    app_docs = [
        ("app-kviz", "Kako radi kviz", "Kviz ima 142 pitanja iz zvaničnog dokumenta. U režimu Vežba vidiš tačan odgovor i objašnjenje odmah; u režimu Ispit odgovaraš bez pauze, a analizu dobijaš na kraju. Opcije se mešaju pri svakom pokretanju.", "index.html"),
        ("app-pitanja", "Baza pitanja", "Baza pitanja ima pretragu, filter po sedam oblasti i otvaranje objašnjenja. Tačan odgovor je označen zelenom bojom. Opcije se mešaju i u bazi.", "pitanja/index.html"),
        ("app-mapa", "Mapa", "Mapa prikazuje zone i aerodrome iz KMZ izdanja 11.10.2021: četiri uslovno zabranjene zone, krugove od 5 km i 1,5 km, CTR zone i aerodrome. To je istorijski prikaz, ne zamena za AIP/NOTAM.", "mapa.html"),
        ("app-komentari", "Komentari", "Komentari su po pitanju, preko GitHub Discussions. Potreban je GitHub nalog; nema anonimnog pristupa ni upload-a. Pravila su na stranici Komentari.", "komentari.html"),
        ("app-izvor", "Izvor pitanja", "Pitanja su iz dokumenta Sadržaj ispita za sticanje potvrde za upravljanje bespilotnim vazduhoplovima, izdanje 02, 01.03.2020. Aplikacija je mali lični projekat i nije povezana sa CAD-om.", "o-izvoru.html"),
        ("app-ispit", "Kako se polaže", "Pitanja zadržavaju format izvornog dokumenta: kod kombinovanih pitanja biraš kombinaciju tvrdnji a–h. Aplikacija ne tvrdi da je ovo zvaničan ispit; za tačan postupak proveri CAD.", "o-izvoru.html"),
    ]
    for doc_id, title, text, url in app_docs:
        add(docs, seen, doc_id=doc_id, kind="app", title=title, text=text, url=url)

    # Wiki chunks.
    for section_id, body in re.findall(r'<section id="([^"]+)">(.*?)</section>', wiki, re.S):
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)
        title = clean(h2.group(1)) if h2 else section_id
        url = f"vodic.html#{section_id}"
        # Rich blocks first; remove them from body so paragraphs are not duplicated.
        blocks = []
        for block_re in [
            r'<div class="callout[^"]*">(.*?)</div>',
            r'<div class="contact-block">(.*?)</div>',
            r'<div class="emergency-strip"[^>]*>(.*?)</div>',
        ]:
            for block in re.findall(block_re, body, re.S):
                blocks.append(block)
                body = body.replace(block, " ")
        for block in blocks:
            add(docs, seen, doc_id=f"wiki-{section_id}-{len(docs)}", kind="wiki", title=title, text=block, url=url)
        for p in re.findall(r"<p[^>]*>(.*?)</p>", body, re.S):
            add(docs, seen, doc_id=f"wiki-{section_id}-{len(docs)}", kind="wiki", title=title, text=p, url=url)
        for li in re.findall(r"<li[^>]*>(.*?)</li>", body, re.S):
            add(docs, seen, doc_id=f"wiki-{section_id}-{len(docs)}", kind="wiki", title=title, text=li, url=url)
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S):
            cells = [clean(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            if cells:
                add(docs, seen, doc_id=f"wiki-{section_id}-{len(docs)}", kind="wiki", title=title, text=" | ".join(cells), url=url)

    # Exam questions.
    for q in questions:
        answer = q["options"][q["correct"]]
        text = f"{q['prompt']} Tačan odgovor: {answer}. {q['explanation']}"
        add(
            docs, seen,
            doc_id=f"q-{q['id']}",
            kind="question",
            title=f"Pitanje {q['id']:03d} — {q['category']}",
            text=text,
            url=f"pitanja/{q['id']:03d}.html",
            extra={"qid": q["id"], "answer": answer, "prompt": q["prompt"]},
        )

    payload = {
        "version": 1,
        "generatedFrom": ["questions.json", "vodic.html"],
        "docs": docs,
    }
    OUT.write_text("window.DRON_ASSISTANT = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"Wrote {len(docs)} docs to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
