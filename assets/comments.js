(function () {
  const cfg = window.DRON_COMMENTS || {};
  const root = document.querySelector('[data-comments]');
  if (!root) return;

  const holder = root.querySelector('[data-comments-holder]');
  const button = root.querySelector('[data-load-comments]');
  const note = root.querySelector('[data-comments-note]');
  const accept = root.querySelector('[data-comments-accept]');
  const term = root.getAttribute('data-term') || 'pitanje';

  function policyLink() {
    const a = document.createElement('a');
    a.href = '../komentari.html';
    a.textContent = 'Pravila komentara';
    return a;
  }

  function disabled(message) {
    if (button) button.hidden = true;
    if (accept) accept.parentElement.hidden = true;
    if (holder) {
      const box = document.createElement('div');
      box.className = 'comments-disabled';
      const strong = document.createElement('strong');
      strong.textContent = 'Komentari su zatvoreni.';
      box.appendChild(strong);
      box.appendChild(document.createTextNode(' ' + message + ' '));
      box.appendChild(policyLink());
      box.appendChild(document.createTextNode('.'));
      holder.replaceChildren(box);
    }
    if (note) note.textContent = 'Bez anonimnog pristupa. Komentari se vezuju za GitHub nalog.';
  }

  if (!cfg || !cfg.enabled) {
    disabled('Kada se GitHub Discussions poveže, ovde će se pojaviti diskusija za ovo pitanje.');
    return;
  }
  if (!cfg.repo || !cfg.repoId || !cfg.categoryId) {
    disabled('Nedostaje GitHub konfiguracija za diskusiju.');
    return;
  }

  if (note) note.textContent = 'Komentari se učitavaju sa GitHub-a, tek na klik. Potreban je GitHub nalog.';
  if (accept && button) {
    button.disabled = true;
    accept.addEventListener('change', function () { button.disabled = !accept.checked; });
  }

  button.addEventListener('click', function () {
    button.disabled = true;
    button.textContent = 'Učitavam komentare…';
    const s = document.createElement('script');
    s.src = 'https://giscus.app/client.js';
    s.async = true;
    s.crossOrigin = 'anonymous';
    s.setAttribute('data-repo', cfg.repo);
    s.setAttribute('data-repo-id', cfg.repoId);
    s.setAttribute('data-category', cfg.category || 'Q&A');
    s.setAttribute('data-category-id', cfg.categoryId);
    s.setAttribute('data-mapping', 'specific');
    s.setAttribute('data-term', term);
    s.setAttribute('data-strict', '1');
    s.setAttribute('data-reactions-enabled', '0');
    s.setAttribute('data-emit-metadata', '0');
    s.setAttribute('data-input-position', 'top');
    s.setAttribute('data-theme', 'light');
    s.setAttribute('data-lang', 'sr');
    s.setAttribute('data-loading', 'lazy');
    holder.replaceChildren(s);
    button.hidden = true;
  });
})();
