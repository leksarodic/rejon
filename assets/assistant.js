(function () {
  const data = window.DRON_ASSISTANT;
  const log = document.getElementById('chatLog');
  const form = document.getElementById('chatForm');
  const input = document.getElementById('chatInput');
  if (!data || !Array.isArray(data.docs) || !log || !form || !input) return;

  const STOP = new Set(('a an i je u na za se da li od do iz sa su koji koja koje šta sta kako ko kome mi me moj može moze treba ili ali o ob po pri the of to and is are be with from what how who which').split(/\s+/));
  const EXPAND = {
    dron: ['bespilotni', 'vazduhoplov', 'uas'],
    dronovi: ['dron', 'bespilotni', 'vazduhoplov'],
    dozvola: ['odobrenje'],
    dozvole: ['odobrenje'],
    max: ['maksimalna', 'maksimalno'],
    visoko: ['visina'],
    registracija: ['registruje', 'upis', 'registrovan'],
    registracije: ['registracija', 'upis'],
    kamera: ['kamera', 'senzor', 'podaci'],
    kazna: ['kazna'],
    kazne: ['kazna'],
    prekrsaj: ['prekršaj'],
    pomoc: ['pomoć', 'hitno'],
  };

  function normalize(value) {
    return String(value ?? '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
  }
  function tokenize(value) {
    return normalize(value).split(/\s+/).filter(t => t.length > 1 && !STOP.has(t));
  }
  function expand(tokens) {
    const out = new Set(tokens);
    tokens.forEach(t => (EXPAND[t] || []).forEach(x => out.add(normalize(x))));
    return Array.from(out);
  }
  function esc(value) {
    return String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  }

  const docs = data.docs.map(doc => {
    const titleTokens = tokenize(doc.title);
    const textTokens = tokenize(doc.text);
    const tokens = [...titleTokens, ...titleTokens, ...textTokens];
    return {...doc, tokens, tf: tokens.reduce((m, t) => (m[t] = (m[t] || 0) + 1, m), {})};
  });
  const N = docs.length;
  const avgdl = docs.reduce((sum, d) => sum + d.tokens.length, 0) / Math.max(N, 1);
  const df = new Map();
  docs.forEach(d => new Set(d.tokens).forEach(t => df.set(t, (df.get(t) || 0) + 1)));
  const idf = new Map(Array.from(df, ([term, count]) => [term, Math.log(1 + (N - count + 0.5) / (count + 0.5))]));

  function rank(query) {
    const qTokens = expand(tokenize(query));
    if (!qTokens.length) return [];
    return docs.map(doc => {
      let score = 0;
      qTokens.forEach(term => {
        const tf = doc.tf[term] || 0;
        if (!tf) return;
        const dl = doc.tokens.length || 1;
        score += (idf.get(term) || 0) * (tf * 2.2) / (tf + 1.2 * (0.25 + 0.75 * dl / avgdl));
      });
      const coverage = qTokens.filter(t => doc.tokens.includes(t)).length / qTokens.length;
      return {doc, score: score * (0.7 + 0.3 * coverage), coverage};
    }).filter(r => r.score > 0).sort((a, b) => b.score - a.score);
  }

  function link(href, label) {
    return {href, label};
  }
  function docLinks(doc) {
    if (doc.kind === 'question') return [link(doc.url, `Otvori pitanje ${String(doc.qid).padStart(3, '0')}`), link('vodic.html', 'Vodič')];
    if (doc.kind === 'wiki') return [link(doc.url, `Vodič: ${doc.title}`), link('mapa.html', 'Mapa')];
    return [link(doc.url, 'Otvori stranicu')];
  }
  function questionAnswer(doc) {
    return {
      text: `Pitanje ${String(doc.qid).padStart(3, '0')}: ${doc.prompt}\n\nTačan odgovor: ${doc.answer}\n\n${doc.text.split('Tačan odgovor:')[1]?.split('. ').slice(1).join('. ') || ''}`.trim(),
      links: docLinks(doc),
    };
  }
  function wikiAnswer(sectionId, count = 2) {
    const selected = docs.filter(d => d.kind === 'wiki' && d.url.endsWith(`#${sectionId}`)).slice(0, count);
    if (!selected.length) return null;
    return {
      text: selected.map(d => d.text.replace(/\s+\|\s+/g, '\n')).join('\n\n').slice(0, 1600),
      links: [link(`vodic.html#${sectionId}`, 'Vodič: ceo odeljak')],
    };
  }

  function answerFor(raw) {
    const q = normalize(raw);
    if (!q) return {text: 'Napiši pitanje, na primer: „Šta važi ispod 250 g?“', links: []};
    if (/^(zdravo|cao|ćao|dobar dan|hello|hei|hi)\b/.test(q)) {
      return {text: 'Zdravo. Pitaj me o pravilima, 250 g, registraciji, kontaktima, rejonima ili konkretnom pitanju iz baze.', links: [link('vodic.html', 'Otvori vodič')]};
    }
    if (/^(hvala|thanks|thank you)\b/.test(q)) return {text: 'Nema na čemu. Ako želiš, mogu da nađem još pitanja iz iste oblasti.', links: []};

    if (/(\beu\b|easa|inostranstv|putovanj|travel|abroad|evrop)/.test(q)) {
      return {
        text: 'U EU/EASA prostoru važe evropska pravila: registracija operatera, vidljiv ID na dronu, remote ID gde je propisan, do 120 m, VLOS, A1/A2/A3 i provera geo-zona. EASA prostor čine 27 država EU plus Island, Lihtenštajn, Norveška i Švajcarska.\n\nSrbija nije EASA država: kao nerezident registruješ se kod nacionalne vazduhoplovne vlasti prve EASA države u kojoj letiš; ta registracija važi i dalje. Srpska registracija/sertifikat se ne pretvaraju automatski u EASA dokument.',
        links: [link('https://www.easa.europa.eu/en/light/topics/guide-drone-operators', 'EASA vodič'), link('https://www.easa.europa.eu/en/light/topics/travelling-drones', 'EASA: putovanje'), link('vodic.html#eu', 'Vodič: EU')],
      };
    }

    const qnum = q.match(/(?:pitanje|pitanja)\s*(\d{1,3})/);
    if (qnum) {
      const doc = docs.find(d => d.kind === 'question' && d.qid === Number(qnum[1]));
      if (doc) return questionAnswer(doc);
      return {text: `Nemam pitanje ${qnum[1]} u bazi. Pitanja su označena od 001 do 142.`, links: [link('pitanja/index.html', 'Indeks pitanja')]};
    }

    if (/(hitno|hitan|nesreca|sudar|ugrozava|112|vatrogas|hitna pomoc)/.test(q)) {
      return {
        text: 'Ako je opasnost u toku: prekini let, udalji dron od ljudi i vazduhoplova i pozovi 112. Ako si u blizini aerodroma, obavesti aerodromsku službu ili kontrolu letenja. Policija je 192, vatrogasci 193, hitna pomoć 194. Direktorat nije hitna služba.',
        links: [link('tel:112', 'Pozovi 112'), link('vodic.html#kontakti', 'Kontakti i hitno')],
      };
    }

    if (/(kontakt|telefon|email|e mail|adresa|flight permissions|dgca|cad)/.test(q)) {
      return {
        text: 'Direktorat civilnog vazduhoplovstva: Skadarska 23, 11000 Beograd; tel. +381 11 292 7000; e-mail dgca@cad.gov.rs.\n\nOdobrenja leta i UAS: flight-permissions@cad.gov.rs; tel. +381 11 292 7016, 292 7019, 292 7047; radni dani 07:30–15:30.\n\nHitno: 112. CAD nije hitna služba.',
        links: [link('https://cad.gov.rs', 'cad.gov.rs'), link('mailto:flight-permissions@cad.gov.rs', 'flight-permissions@cad.gov.rs'), link('vodic.html#kontakti', 'Svi kontakti')],
      };
    }

    if (/(250|0[.,]25|0[.,]250)/.test(q)) {
      return {
        text: 'Do 1. marta 2027: dron je van Pravilnika ako istovremeno ima MTOM manju od 250 g, maksimalnu brzinu do 19 m/s i kinetičku energiju do 80 J. Tada nema kategoriju ni upis.\n\nOd 1. marta 2027: operater se registruje ako dron ima 250 g ili više, ako udarom može da prenese više od 80 J, ili ako ima kameru/senzor koji prikuplja podatke o ličnosti. Zato 249 g sa kamerom više nije automatski „bez registracije“.',
        links: [link('vodic.html#ispod-250', 'Vodič: ispod 250 g'), link('vodic.html#od-2027', 'Šta važi od 2027.')],
      };
    }

    if (/(2027|1\. mart|mart 2027)/.test(q)) {
      return {
        text: 'Od 1. marta 2027. primenjuju se novi Pravilnik 117/2025 (sa izmenama 43/2026 i 82/2026) i Uredba o geografskim zonama 69/2026. Uvode se otvorena kategorija A1/A2/A3, klase C0–C4, osnovna visina do 120 m i registracija operatera, uključujući dronove sa kamerom. Do tada važe sadašnja pravila.',
        links: [link('vodic.html#od-2027', 'Vodič: od 2027.'), link('vodic.html#zone-2027', 'Geo-zone od 2027.')],
      };
    }

    if (/(policij|obavestenj|obavestavam|obavestiti)/.test(q)) {
      return {
        text: 'Za let iznad ili blizu ljudi, blizu značajne infrastrukture ili u uslovno zabranjenoj zoni obaveštava se mesno nadležna jedinica policije: najkasnije 5 radnih dana pre leta, odnosno 24 časa pre ako su razlozi hitnosti. Za let bliže od 500 m od državnih objekata takođe se šalje obaveštenje policiji u istom roku.\n\nOvo nije isto što i hitni poziv 112; ako je opasnost u toku, prvo 112.',
        links: [link('pitanja/070.html', 'Pitanje 070'), link('pitanja/099.html', 'Pitanje 099'), link('vodic.html#let', 'Osnovna pravila')],
      };
    }

    if (/(koji propis|koji zakon|po kom propisu|pravilnik)/.test(q) && !/(pitanje|pitanja)/.test(q)) {
      return {
        text: 'Do 1. marta 2027. glavni specijalni propis je Pravilnik o bespilotnim vazduhoplovima (1/20). Od 1. marta 2027. primenjuje se Pravilnik 117/2025 (sa izmenama 43/2026 i 82/2026) i Uredba o geografskim zonama 69/2026. Zakon o vazdušnom saobraćaju (19/2025) uređuje registraciju operatera i okvir.',
        links: [link('vodic.html#izvori', 'Izvori'), link('vodic.html#od-2027', 'Šta važi od 2027.')],
      };
    }

    if (/(prijav.*let|odobrenje.*let|odobrenje za let|alokacij.*prostor|flight permissions)/.test(q)) {
      return {
        text: 'Za let koji traži odobrenje obrati se Direktoratu: flight-permissions@cad.gov.rs, tel. +381 11 292 7016, 292 7019, 292 7047, radni dani 07:30–15:30. Za alokaciju vazdušnog prostora zahtev se podnosi jedinici za upravljanje vazdušnim prostorom u okviru SMATSA-e.\n\nDo 2027. odobrenje i alokacija traže se za let iznad 100 m, blizinu aerodroma, uslovno zabranjene zone i druge posebne letove. Od 2027. osnovna visina je 120 m, a geo-zone i pravila su u vodiču.',
        links: [link('mailto:flight-permissions@cad.gov.rs', 'flight-permissions@cad.gov.rs'), link('vodic.html#let', 'Kada treba odobrenje'), link('vodic.html#zone-2027', 'Geo-zone')],
      };
    }

    if (/(koliko traje|trajanje ispita|vreme ispita)/.test(q)) {
      return {text: 'U bazi nema podatka o zvaničnom trajanju ispita. Aplikacija meri vreme tvoje vežbe, ali to nije zvanični rok. Za tačan postupak i trajanje proveri Direktorat.', links: [link('o-izvoru.html', 'O izvoru'), link('https://cad.gov.rs/strana/23311/bespilotni-vazduhoplovi-dronovi', 'CAD — UAS')]};
    }

    if (/(registr|upis|upisuje)/.test(q)) {
      return {
        text: 'Do 1. marta 2027: kategorije 3 i 4 upisuju se u Evidenciju uvek; kategorije 1 i 2 samo za posebne letove (iznad 100 m, blizu aerodroma, dalje od 500 m, iznad/blizu ljudi, u uslovno zabranjenoj zoni, noću, sa spoljnim teretom ili izbacivanjem).\n\nOd 1. marta 2027: registracija operatera je obavezna za dron ≥250 g, udar >80 J ili dron sa kamerom/senzorom; za posebnu ili sertifikovanu kategoriju uvek, bez obzira na masu.',
        links: [link('vodic.html#upis', 'Kada se dron upisuje'), link('vodic.html#ispod-250', 'Ispod 250 g')],
      };
    }

    if (/(visin|100\s*m|120\s*m|koliko visoko)/.test(q)) {
      return {
        text: 'Do 1. marta 2027. osnovna granica je 100 m iznad tla bez prethodnog odobrenja i alokacije. Od 1. marta 2027. osnovna granica je 120 m; iznad toga potrebna je alokacija vazdušnog prostora.',
        links: [link('vodic.html#let', 'Osnovna pravila leta'), link('vodic.html#od-2027', 'Pravila od 2027.')],
      };
    }

    if (/(aerodrom|helidrom|arp|5\s*km|1[.,]?5\s*km|3\s*km)/.test(q)) {
      return {
        text: 'Do 2027: u granicama aerodroma uz odobrenje operatera aerodroma; u blizini (5 km ili 1,5 km od ARP) uz odobrenje Direktorata i alokaciju.\n\nOd 2027: 3 km od ivice osnovne staze za aerodrome iz Priloga 1, 1,5 km za ostale; u otvorenoj kategoriji izuzetak je do 30 m visine i najmanje 1 km od ivice staze.',
        links: [link('mapa.html', 'Mapa aerodroma'), link('vodic.html#zone-2027', 'Geo-zone od 2027.')],
      };
    }

    if (/(iznad ljudi|blizu ljudi|30\s*m|ljudi)/.test(q)) {
      return {
        text: 'Horizontalna udaljenost od ljudi ne sme biti manja od 30 m. Let iznad ljudi je dozvoljen samo uz prethodno odobrenje Direktorata i uz ispunjene uslove za kategoriju i opremu.',
        links: [link('vodic.html#let', 'Osnovna pravila leta'), link('pitanja/094.html', 'Pitanje 094')],
      };
    }

    if (/(kategorij|0 9|4 kg|25 kg|150 kg)/.test(q)) {
      return {
        text: 'Kategorije do 2027: 1 = manje od 0,9 kg; 2 = 0,9 do manje od 4 kg; 3 = 4 do manje od 25 kg; 4 = 25 do 150 kg. Kategorije 3 i 4 upisuju se uvek, a 1 i 2 samo za posebne letove.',
        links: [link('vodic.html#trenutno', 'Tabela kategorija'), link('vodic.html#upis', 'Kada se upisuje')],
      };
    }

    if (/(500\s*m|udaljenost od operatera|dolet)/.test(q)) {
      return {
        text: 'Maksimalna udaljenost od operatera je 500 m bez posebnog odobrenja. Veću udaljenost može odobriti Direktorat uz procenu rizika.',
        links: [link('vodic.html#let', 'Osnovna pravila leta'), link('pitanja/092.html', 'Pitanje 092')],
      };
    }

    if (/\bmapa\b|\bkarta\b/.test(q)) {
      const doc = docs.find(d => d.id === 'app-mapa');
      if (doc) return {text: doc.text, links: docLinks(doc)};
    }
    if (/(komentar|diskusij)/.test(q)) {
      const doc = docs.find(d => d.id === 'app-komentari');
      if (doc) return {text: doc.text, links: docLinks(doc)};
    }
    if (/(kako da vezbam|kako da ucim|kviz|ispit|presek|rezultat)/.test(q)) {
      const doc = docs.find(d => d.id === 'app-kviz');
      if (doc) return {text: doc.text, links: docLinks(doc)};
    }
    if (/(kazna|kazne|glob|prekrsaj)/.test(q)) {
      return {text: 'U ovoj bazi nema pouzdanih podataka o visini kazni. Ne bih da izmišljam iznos. Proveri Zakon o vazdušnom saobraćaju i aktuelne propise ili pitaj Direktorat.', links: [link('vodic.html#izvori', 'Izvori')]};
    }

    const ranked = rank(raw);
    if (ranked.length && ranked[0].score > 1.1 && ranked[0].coverage >= 0.2) {
      const top = ranked[0].doc;
      if (top.kind === 'question') return questionAnswer(top);
      return {text: top.text.replace(/\s+\|\s+/g, '\n').slice(0, 1600), links: docLinks(top)};
    }

    return {
      text: 'Nisam siguran na šta tačno misliš. Probaj konkretnije: „ispod 250 g“, „registracija“, „maksimalna visina“, „kontakt CAD“, „rejon IV“ ili napiši broj pitanja, na primer „pitanje 83“.',
      links: [link('vodic.html', 'Otvori vodič'), link('pitanja/index.html', 'Indeks pitanja')],
    };
  }

  function addMessage(role, text, links = []) {
    const wrap = document.createElement('div');
    wrap.className = `chat-msg ${role}`;
    const who = document.createElement('span');
    who.className = 'chat-who';
    who.textContent = role === 'user' ? 'Ti' : 'Asistent';
    const p = document.createElement('p');
    p.textContent = text;
    wrap.append(who, p);
    if (links.length) {
      const row = document.createElement('div');
      row.className = 'chat-links';
      links.forEach(item => {
        const a = document.createElement('a');
        a.href = item.href;
        a.textContent = item.label;
        if (item.href.startsWith('http') || item.href.startsWith('tel:')) {
          a.target = '_blank';
          a.rel = 'noopener';
        }
        row.appendChild(a);
      });
      wrap.appendChild(row);
    }
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
  }

  function submit() {
    const value = input.value.trim();
    if (!value) return;
    addMessage('user', value);
    const answer = answerFor(value);
    window.setTimeout(() => addMessage('bot', answer.text, answer.links), 120);
    input.value = '';
    input.style.height = '';
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    submit();
  });
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      submit();
    }
  });
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = `${Math.min(input.scrollHeight, 120)}px`;
  });
  document.querySelectorAll('[data-prompt]').forEach(button => {
    button.addEventListener('click', () => {
      input.value = button.dataset.prompt;
      input.focus();
      submit();
    });
  });
})();
