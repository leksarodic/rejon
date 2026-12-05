(function () {
  var dataEl = document.getElementById('courseData');
  if (!dataEl) return;
  var episodes;
  try {
    episodes = JSON.parse(dataEl.textContent);
  } catch (e) {
    return;
  }
  var player = document.getElementById('coursePlayer');
  var meta = document.getElementById('courseNowMeta');
  var title = document.getElementById('courseNowTitle');
  var desc = document.getElementById('courseNowDesc');
  var link = document.getElementById('courseEpisodeLink');
  var next = document.getElementById('courseNext');
  var cards = Array.prototype.slice.call(document.querySelectorAll('[data-episode]'));
  if (!player || !meta || !title || !desc || !link || !next) return;
  var current = 1;

  function setEpisode(num, play) {
    var ep = episodes.filter(function (e) { return e.num === num; })[0];
    if (!ep) return;
    current = num;
    player.poster = ep.poster;
    player.src = ep.video;
    var old = player.querySelector('track');
    if (old) old.remove();
    var track = document.createElement('track');
    track.kind = 'captions';
    track.label = 'Srpski';
    track.srclang = 'sr';
    track.src = ep.captions;
    track.default = false;
    player.appendChild(track);
    player.load();
    meta.textContent = 'Epizoda ' + ep.num + ' · ' + ep.duration;
    title.textContent = ep.title;
    desc.textContent = ep.desc;
    link.href = ep.page;
    cards.forEach(function (card) {
      card.classList.toggle('is-active', Number(card.dataset.episode) === num);
    });
    try {
      history.replaceState(null, '', '#ep' + String(num).padStart(2, '0'));
    } catch (e) {}
    if (play) {
      var p = player.play();
      if (p && p.catch) p.catch(function () {});
    }
  }

  cards.forEach(function (card) {
    card.addEventListener('click', function (event) {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      setEpisode(Number(card.dataset.episode), true);
      var block = document.getElementById('player');
      if (block && block.scrollIntoView) block.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });

  next.addEventListener('click', function () {
    var i = episodes.map(function (e) { return e.num; }).indexOf(current);
    var ep = episodes[(i + 1) % episodes.length];
    setEpisode(ep.num, true);
  });

  var m = location.hash.match(/^#ep(\d{2})$/);
  if (m) setEpisode(Number(m[1]), false);
})();
