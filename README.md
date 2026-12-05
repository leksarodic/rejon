# Rejon — dron pravila, pitanja i mapa

Mali, nezavisan projekat za vežbanje provere znanja o upravljanju bespilotnim vazduhoplovima.

**Repo:** https://github.com/leksarodic/rejon  
**Live:** https://leksarodic.github.io/rejon/

> **Nisam povezan sa Direktoratom civilnog vazduhoplovstva Republike Srbije (CAD).** CAD ga nije odobrio, podržao niti je učestvovao u izradi ovog projekta. Zvanični izvor pitanja je dokument objavljen na sajtu `cad.gov.rs`; pre ispita proverite važeće propise.

## Screenshots

<img src="docs/home.jpg" alt="Rejon — početna" width="720" style="display:block;margin:12px 0">
<img src="docs/quiz.jpg" alt="Kviz" width="720" style="display:block;margin:12px 0">
<img src="docs/map.jpg" alt="Mapa vazdušnog prostora" width="720" style="display:block;margin:12px 0">

## Šta je unutra

- **142 pitanja** iz dokumenta „Sadržaj ispita za sticanje potvrde za upravljanje bespilotnim vazduhoplovima“ (izdanje 02, 01.03.2020).
- Tačni odgovori su preuzeti iz zvaničnog ključa (u dokumentu su pod slovom **a**), a u kvizu i u bazi se ponuđene opcije mešaju.
- Objašnjenje za svako pitanje.
- Dva režima: **Vežba** (odmah povratna informacija) i **Ispit** (analiza na kraju).
- Filter po oblasti, pretraga baze, statistika napretka u `localStorage`.
- Pitanja sa kombinacijama prikazuju tvrdnje `a–h` i ponuđene kombinacije, kao u izvornom dokumentu.
- **142 statičke stranice pitanja** za SEO, indeks pitanja, sitemap i robots.txt.
- **Interaktivna mapa** uslovno zabranjenih zona, aerodroma, 5 km i 1,5 km krugova i CTR zona iz KMZ izdanja 11.10.2021.
- **Mali vodič** kroz srpska pravila: ispod 250 g, kategorije, upis, osnovna ograničenja, kontakti CAD-a, promene od 1. marta 2027. i putovanje sa dronom u EU/EASA prostor.
- **Lokalni asistent**: pretraga kroz pitanja, vodič i kontakte, bez servera i bez slanja upita. Nije generativni LLM i ne preuzima model.
- **Pauza**: mala canvas igra „Leti između zona“. Otvara se linkom „Pauza“ u footeru ili kucanjem `dron` na početnoj.
- Diskusija po pitanju preko GitHub Discussions (giscus), sa GitHub nalogom kao jedinim identitetom.
- Svetla tema inspirisana letačkom kartom; bez eksternih biblioteka i bez build koraka za sam sajt.

## Objavljivanje na GitHub Pages

1. Napravi novi GitHub repozitorijum, poželjno sa imenom `dron`.
2. Ubaci sadržaj ovog foldera u koren repozitorijuma:
   - `index.html`
   - `pitanja/`
   - `assets/`
   - `sources/`
   - `vodic.html`
   - `asistent.html`
   - `mapa.html`
   - `o-izvoru.html`
   - `komentari.html`
   - `sitemap.xml`
   - `robots.txt`
   - `site.config.json`
   - `questions.json`
   - `README.md`
3. U repozitorijumu otvori **Settings → Pages**.
4. Pod **Build and deployment** izaberi **Deploy from a branch**.
5. Izaberi granu `main` i folder `/ (root)`, pa sačuvaj.
6. GitHub će objaviti stranicu na `https://<korisnik>.github.io/<repo>/`.

### Podesi osnovni URL

U `site.config.json` je podrazumevani `baseUrl`:

```json
"baseUrl": "https://leksarodic.github.io/rejon"
```

Ako se repozitorijum zove drugačije, promeni ovu vrednost pre objavljivanja i ponovo pokreni generator:

```bash
cd dron
python3 tools/build_seo.py
python3 tools/build_course.py
```

Generator osvežava kanonične URL-ove, sitemap, robots.txt i sve statičke stranice. `build_course.py` pravi `kurs.html` i sedam stranica epizoda.

Ako menjaš KMZ izvor, pokreni i:

```bash
cd dron
python3 tools/build_map.py
```

## Komentari: GitHub Discussions (giscus)

Komentari su namerno **strogi i bez anonimnog pristupa**:

- komentar može poslati samo prijavljeni GitHub korisnik;
- nema gostujućih poruka, upload-a ni posebne registracije na sajtu;
- komentari se ne čuvaju u projektu, već kao GitHub Discussions niti;
- moderacija, brisanje, zaključavanje i prijava zloupotrebe ostaju na GitHub-u;
- giscus se učitava tek kada korisnik klikne „Učitaj komentare“, pa se GitHub ne poziva bez odluke korisnika.

Komentari su **povezani** sa repozitorijumom `leksarodic/rejon`, kategorija `Q&A`. Ostaje jednokratna instalacija **giscus** aplikacije na repo; bez nje panel prikazuje link za instalaciju umesto iframe-a.

Postupak za novi repo:

1. Repozitorijum mora biti javan.
2. Uključi **Discussions** u repozitorijumu.
3. Instaliraj **giscus** na repozitorijum: [github.com/apps/giscus/installations/new](https://github.com/apps/giscus/installations/new).
4. Otvori [giscus.app](https://giscus.app), unesi repozitorijum i izaberi kategoriju `Q&A`.
5. Iz stranice kopiraj `data-repo-id` i `data-category-id`.
6. U `site.config.json` postavi:

```json
"comments": {
  "enabled": true,
  "provider": "giscus",
  "repo": "tvoj-user/tvoj-repo",
  "repoId": "REPO_ID",
  "category": "Q&A",
  "categoryId": "CATEGORY_ID"
}
```

7. Ponovo pokreni `python3 tools/build_seo.py`.

Bez koraka 6 komentari ostaju zatvoreni i prikazuje se samo pravilo komentarisanja. To je namerno: nema polupovezanog sistema koji bi izgledao kao da radi.

## Lokalni asistent

`asistent.html` je mali asistent koji radi u pregledaču. Ne preuzima generativni model i ne šalje upite na server: koristi lokalnu BM25 pretragu kroz 142 pitanja, vodič i kontakte. Može da nađe pitanje po broju i odgovori na najčešća pitanja o pravilima.

Posle izmene pitanja ili vodiča pokreni:

```bash
cd dron
python3 tools/build_seo.py
python3 tools/build_course.py
python3 tools/build_assistant_data.py
```

## Video kurs

`kurs.html` je galerija i plejer kursa. Sedam epizoda je u `kurs/01.html`–`kurs/07.html`, sa video plejerom, titlovima, ključnim porukama i linkovima ka pitanjima iz oblasti. Video fajlovi su u `assets/video/` (MP4), posteri u `assets/video/posters/` (WebP), a transkripti u `assets/video/transcripts/` (VTT). Glas je generisan Gemini TTS modelom (voice Kore, `sr-RS`).

## Vodič

`vodic.html` je kratak, proveren pregled: kontakti Direktorata i hitnih službi, pravilo ispod 250 g, kategorije 1–4, upis, osnovna pravila leta, promene od 1. marta 2027. i geo-zone. Sadrži datum provere i linkove na zvanične izvore; nije pravni savet.

## Mapa

Mapa je informativni prikaz KMZ izdanja od 11.10.2021. Nije zamena za važeći AIP, NOTAM ili odobrenje. Podaci o zonama i aerodromima se učitavaju iz `assets/map-data.js`, granica Srbije je lokalna vektorska granica (Natural Earth) koja uključuje Kosovo i Metohiju, a podloga je satelitski snimak Esri World Imagery. Nema zastava u podlozi.

## Lokalno otvaranje

`index.html` može da se otvori direktno iz pregledača. Za statičke stranice pitanja i komentare preporučuje se lokalni server:

```bash
cd dron
python3 -m http.server 8080
# otvori http://localhost:8080
```

## Fajlovi

| Putanja | Namena |
| --- | --- |
| `index.html` | Glavna SPA stranica: kviz, baza, statistika. |
| `pitanja/` | 142 statičke stranice pitanja + indeks. CSS je ugrađen da stranice rade i kada se otvore direktno preko `file://`. |
| `questions.json` | Baza pitanja, odgovora, referenci i objašnjenja. |
| `assets/site.css` | Zajednički stil za SPA i statičke stranice. |
| `assets/fonts/` | Lokalno hostovani fontovi (Barlow Condensed i Atkinson Hyperlegible, SIL OFL). |
| `vodic.html` | Mali vodič kroz pravila, kontakte i promene od 2027. |
| `asistent.html` | Lokalni asistent za pitanja. |
| `assets/game.js` | Mala canvas igra „Leti između zona“. |
| `assets/assistant.js` | BM25 pretraga i odgovori iz baze. |
| `assets/assistant-data.js` | Generisana baza za asistenta. |
| `tools/build_assistant_data.py` | Pravi `assistant-data.js` iz pitanja i vodiča. |
| `kurs.html`, `kurs/` | Video kurs: galerija, plejer i sedam stranica epizoda. |
| `assets/video/` | MP4 epizode, WebP posteri i VTT transkripti. |
| `assets/course.css`, `assets/course.js` | Stil i plejer kursa. |
| `tools/build_course.py` | Generator kursa i stranica epizoda. |
| `mapa.html` | Interaktivna mapa vazdušnog prostora. |
| `assets/map.js` | Leaflet logika, slojevi, pretraga i lista objekata. |
| `assets/map-data.js` | GeoJSON iz KMZ fajla, generisan lokalno. |
| `assets/vendor/leaflet/` | Lokalno hostovan Leaflet. |
| `sources/LY_11.10.2021.kmz` | Izvorni KMZ fajl. |
| `sources/serbia-boundary.geojson` | Lokalna granica Srbije (Natural Earth), uključuje Kosovo i Metohiju. |
| `tools/build_map.py` | Pretvara KMZ u `assets/map-data.js`. |
| `assets/comments.js` | Učitavanje giscus komentara na klik. |
| `assets/comments-config.js` | Generisana konfiguracija komentara. |
| `tools/build_seo.py` | Generator statičkih stranica, indeksa, sitemap-a i konfiguracije. |
| `site.config.json` | Osnovni URL i GitHub/giscus podešavanja. |
| `sitemap.xml`, `robots.txt` | SEO indeksiranje. |
| `o-izvoru.html`, `komentari.html` | Statičke stranice o izvoru i pravilima. |

## Napomena o tačnosti

Pitanja i ključ su preuzeti iz dokumenta iz 2020. Propisi se mogu promeniti. Projekat je za vežbanje i ne zamenjuje zvaničnu proveru znanja. Kod nekoliko pitanja iz izvornika postoje jezičke ili logičke nedoslednosti; zadržan je izvorni ključ, a objašnjenje ukazuje na kontekst.
