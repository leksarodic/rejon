(function () {
  const overlay = document.getElementById('gameOverlay');
  const canvas = document.getElementById('droneGame');
  const ctx = canvas ? canvas.getContext('2d') : null;
  if (!overlay || !canvas || !ctx) return;

  const scoreEl = document.getElementById('gameScore');
  const bestEl = document.getElementById('gameBest');
  const startPanel = document.getElementById('gameStartPanel');
  const overPanel = document.getElementById('gameOverPanel');
  const finalScore = document.getElementById('gameFinalScore');
  const overText = document.getElementById('gameOverText');
  const startBtn = document.getElementById('gameStart');
  const retryBtn = document.getElementById('gameRetry');
  const closeBtn = document.getElementById('gameClose');
  const backBtn = document.getElementById('gameBack');
  const BEST_KEY = 'rejonDroneBest';

  let open = false;
  let state = 'idle';
  let W = 0, H = 0, dpr = 1;
  let raf = null;
  let lastTime = 0;
  let lastFocus = null;
  let distance = 0;
  let speed = 190;
  let spawnTimer = 1.1;
  let obstacles = [];
  let best = 0;
  try { best = Number(localStorage.getItem(BEST_KEY) || 0) || 0; } catch (e) { best = 0; }
  const drone = {x: 0, y: 0, vy: 0, angle: 0};
  const gravity = 1350;
  const impulse = -430;

  bestEl.textContent = best;

  function resize() {
    const rect = canvas.getBoundingClientRect();
    W = Math.max(1, rect.width);
    H = Math.max(1, rect.height);
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function reset() {
    distance = 0;
    speed = 190;
    spawnTimer = 1.1;
    obstacles = [];
    drone.x = W * 0.23;
    drone.y = H * 0.46;
    drone.vy = 0;
    drone.angle = 0;
    scoreEl.textContent = '0';
    draw();
  }

  function start() {
    if (state === 'running') return;
    state = 'running';
    startPanel.classList.add('hidden');
    overPanel.classList.add('hidden');
    reset();
    lastTime = performance.now();
    if (!raf) raf = requestAnimationFrame(loop);
  }

  function crash() {
    if (state !== 'running') return;
    state = 'over';
    const score = Math.floor(distance / 10);
    if (score > best) {
      best = score;
      try { localStorage.setItem(BEST_KEY, String(best)); } catch (e) {}
      bestEl.textContent = best;
      overText.textContent = 'Novi rekord. Rekord se čuva u ovom pregledaču.';
    } else {
      overText.textContent = `Rekord: ${best} m. Rekord se čuva u ovom pregledaču.`;
    }
    finalScore.textContent = `${score} m`;
    overPanel.classList.remove('hidden');
  }

  function flap() {
    if (state === 'idle') { start(); return; }
    if (state !== 'running') return;
    drone.vy = impulse;
    drone.angle = -0.28;
  }

  function spawn() {
    const gapH = Math.max(126, 176 - distance / 2600);
    const margin = 58;
    const gapY = margin + gapH / 2 + Math.random() * Math.max(1, H - margin * 2 - gapH);
    obstacles.push({x: W + 30, w: 52, gapY, gapH});
  }

  function circleRect(cx, cy, r, x, y, w, h) {
    const nx = Math.max(x, Math.min(cx, x + w));
    const ny = Math.max(y, Math.min(cy, y + h));
    const dx = cx - nx, dy = cy - ny;
    return dx * dx + dy * dy <= r * r;
  }

  function update(dt) {
    speed = Math.min(285, 190 + distance / 900);
    distance += speed * dt;
    scoreEl.textContent = String(Math.floor(distance / 10));
    drone.vy += gravity * dt;
    drone.y += drone.vy * dt;
    drone.angle += ((Math.max(-0.45, Math.min(0.55, drone.vy / 900))) - drone.angle) * Math.min(1, dt * 9);
    const r = 14;
    if (drone.y < r + 5) { drone.y = r + 5; drone.vy = 0; }
    if (drone.y > H - r - 5) { crash(); return; }

    spawnTimer -= dt;
    if (spawnTimer <= 0) {
      spawn();
      spawnTimer = Math.max(1.12, 1.62 - distance / 9000);
    }

    for (const o of obstacles) {
      o.x -= speed * dt;
      const topH = o.gapY - o.gapH / 2;
      const bottomY = o.gapY + o.gapH / 2;
      if (circleRect(drone.x, drone.y, r, o.x, 0, o.w, topH) ||
          circleRect(drone.x, drone.y, r, o.x, bottomY, o.w, H - bottomY)) {
        crash();
        return;
      }
    }
    obstacles = obstacles.filter(o => o.x + o.w > -20);
  }

  function drawBackground() {
    ctx.fillStyle = '#F2F5F9';
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = '#DCE5EF';
    ctx.lineWidth = 1;
    for (let x = 0; x < W; x += 44) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 0; y < H; y += 44) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }
    ctx.save();
    ctx.strokeStyle = '#C9D7E6';
    ctx.setLineDash([4, 9]);
    ctx.beginPath();
    ctx.moveTo(0, H * 0.72);
    ctx.bezierCurveTo(W * 0.28, H * 0.60, W * 0.58, H * 0.80, W, H * 0.66);
    ctx.stroke();
    ctx.restore();
  }

  function drawObstacles() {
    for (const o of obstacles) {
      const topH = o.gapY - o.gapH / 2;
      const bottomY = o.gapY + o.gapH / 2;
      ctx.fillStyle = '#F4DCD2';
      ctx.strokeStyle = '#B94A27';
      ctx.lineWidth = 1.4;
      ctx.setLineDash([6, 4]);
      ctx.fillRect(o.x, 0, o.w, topH);
      ctx.strokeRect(o.x + 0.5, 0.5, o.w - 1, topH - 1);
      ctx.fillRect(o.x, bottomY, o.w, H - bottomY);
      ctx.strokeRect(o.x + 0.5, bottomY + 0.5, o.w - 1, H - bottomY - 1);
      ctx.setLineDash([]);
      ctx.fillStyle = '#A94225';
      ctx.font = '600 10px "Barlow Condensed", sans-serif';
      ctx.textAlign = 'center';
      const label = 'ZONA';
      if (topH > 36) ctx.fillText(label, o.x + o.w / 2, Math.min(topH - 10, 22));
      if (H - bottomY > 36) ctx.fillText(label, o.x + o.w / 2, Math.min(H - 10, bottomY + 18));
    }
  }

  function drawDrone() {
    ctx.save();
    ctx.translate(drone.x, drone.y);
    ctx.rotate(drone.angle);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.strokeStyle = '#123F63';
    ctx.lineWidth = 2;
    // arms and rotors
    [[-18, -7], [18, -7], [-18, 7], [18, 7]].forEach(([x, y]) => {
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.lineTo(x * 0.62, y * 0.62);
      ctx.stroke();
      ctx.fillStyle = '#FBFCFE';
      ctx.beginPath();
      ctx.arc(x, y, 5.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    });
    // body
    ctx.fillStyle = '#FBFCFE';
    ctx.beginPath();
    ctx.ellipse(0, 0, 10, 7, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // camera
    ctx.fillStyle = '#B94A27';
    ctx.beginPath();
    ctx.arc(0, 2.5, 2.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function draw() {
    drawBackground();
    drawObstacles();
    drawDrone();
  }

  function loop(ts) {
    if (!open) { raf = null; return; }
    const dt = Math.min(0.033, Math.max(0, (ts - lastTime) / 1000));
    lastTime = ts;
    if (state === 'running') update(dt);
    draw();
    raf = requestAnimationFrame(loop);
  }

  function openGame() {
    if (open) return;
    open = true;
    lastFocus = document.activeElement;
    overlay.classList.remove('hidden');
    document.body.classList.add('game-open');
    resize();
    state = 'idle';
    startPanel.classList.remove('hidden');
    overPanel.classList.add('hidden');
    reset();
    window.setTimeout(() => { resize(); reset(); startBtn.focus(); }, 40);
    lastTime = performance.now();
    if (!raf) raf = requestAnimationFrame(loop);
  }

  function closeGame() {
    if (!open) return;
    open = false;
    state = 'idle';
    if (raf) cancelAnimationFrame(raf);
    raf = null;
    overlay.classList.add('hidden');
    document.body.classList.remove('game-open');
    if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus();
  }

  function keyHandler(event) {
    if (!open) return;
    if (event.key === 'Escape') {
      event.preventDefault();
      closeGame();
      return;
    }
    if (event.key === ' ' || event.key === 'Spacebar' || event.key === 'ArrowUp') {
      event.preventDefault();
      flap();
    }
  }

  document.addEventListener('keydown', keyHandler);
  window.addEventListener('resize', () => { if (open) { resize(); if (state !== 'running') reset(); } });

  document.querySelectorAll('[data-game-open]').forEach(el => {
    el.addEventListener('click', (event) => {
      event.preventDefault();
      openGame();
    });
  });

  startBtn.addEventListener('click', start);
  retryBtn.addEventListener('click', start);
  closeBtn.addEventListener('click', closeGame);
  backBtn.addEventListener('click', closeGame);
  canvas.addEventListener('pointerdown', (event) => {
    event.preventDefault();
    flap();
  });

  // Hidden discovery: type "dron" while on the home screen.
  let sequence = '';
  document.addEventListener('keydown', (event) => {
    if (open || event.metaKey || event.ctrlKey || event.altKey) return;
    const home = document.getElementById('view-home');
    if (!home || home.classList.contains('hidden')) return;
    if (event.target && /INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
    if (event.key.length !== 1) return;
    sequence = (sequence + event.key.toLowerCase()).slice(-4);
    if (sequence === 'dron') {
      sequence = '';
      event.preventDefault();
      openGame();
    }
  });
})();
