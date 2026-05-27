// ── Constants ──────────────────────────────────────────────────────────────

const SEED = 9789869866262n;

const PREFERENCES = {
  '8':  'I want to see new research on quantum computing, developments in Machine Learning research, and politics with a special focus on Europe.',
  'a':  'I want to improve my current feed by specifying interests not represented by my current feed like: music, biking, meditation, architecture.',
  'f':  'I want a videogame development feed and to avoid posts containing news, sad, rude or controversial content, quote-dunking, politics, discussions, or polarizing content.',
};

// ── Seeded PRNG (mulberry32, safe with BigInt seed) ────────────────────────

function makePRNG(seed) {
  // Reduce BigInt seed to 32-bit uint
  let state = Number(seed % 0xFFFFFFFFn) >>> 0;
  return function () {
    state |= 0;
    state = state + 0x6D2B79F5 | 0;
    let t = Math.imul(state ^ (state >>> 15), 1 | state);
    t = t + Math.imul(t ^ (t >>> 7), 61 | t) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function shuffle(arr, rng) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// ── Session ────────────────────────────────────────────────────────────────

let session = null;   // { seed, uris, groups, prefPermutation, blocks, progress }
let itemStartTime = null;
let lastPref = null;  // tracks the preference shown on the previous item

// blocks: array of 15 { group, pref, order: [indices into groups[group]] }
// progress: { blockIdx, itemIdx }  (next item to show)

function buildSession(uris) {
  const rng1 = makePRNG(SEED);
  const rng2 = makePRNG(SEED + 1n);
  const rng3base = SEED + 2n;

  // Level 1: shuffle URIs, assign to groups by stride
  const shuffled = shuffle(uris, rng1);
  const groups = { G1: [], G2: [], G3: [], G4: [], G5: [] };
  const gKeys = ['G1','G2','G3','G4','G5'];
  shuffled.forEach((uri, i) => groups[gKeys[i % 5]].push(uri));

  // Level 2: shuffle preference labels
  const prefPermutation = shuffle(['8','a','f'], rng2); // [x, y, z]

  // Latin-square block schedule: cycles x,y,z across groups
  // Blocks 1-15: group cycles G1..G5 three times; pref slot cycles x,y,z
  const blocks = [];
  const slotCycle = [0,1,2, 0,1,2, 0,1,2, 0,1,2, 0,1,2]; // length 15
  const groupCycle= [0,1,2,3,4, 0,1,2,3,4, 0,1,2,3,4];
  for (let b = 0; b < 15; b++) {
    const g = gKeys[groupCycle[b]];
    const pref = prefPermutation[slotCycle[b]];
    // Level 3: shuffle within-block order
    const rngB = makePRNG(rng3base + BigInt(b));
    const indices = groups[g].map((_, i) => i);
    const order = shuffle(indices, rngB);
    blocks.push({ group: g, pref, order });
  }

  return {
    seed: SEED.toString(),
    uris,
    groups,
    prefPermutation,
    blocks,
    progress: { blockIdx: 0, itemIdx: 0 },
  };
}

function totalItems() {
  return session.blocks.reduce((s, b) => s + b.order.length, 0);
}

function completedItems(s = session) {
  let count = 0;
  for (let b = 0; b < s.progress.blockIdx; b++) count += s.blocks[b].order.length;
  count += s.progress.itemIdx;
  return count;
}

function currentItem() {
  const { blockIdx, itemIdx } = session.progress;
  if (blockIdx >= session.blocks.length) return null;
  const block = session.blocks[blockIdx];
  if (itemIdx >= block.order.length) return null;
  const uri = session.groups[block.group][block.order[itemIdx]];
  return { uri, pref: block.pref, blockNum: blockIdx + 1, group: block.group };
}

function advance() {
  const block = session.blocks[session.progress.blockIdx];
  session.progress.itemIdx++;
  if (session.progress.itemIdx >= block.order.length) {
    session.progress.blockIdx++;
    session.progress.itemIdx = 0;
  }
  saveSession();
}

// ── Storage ────────────────────────────────────────────────────────────────

function saveSession() {
  localStorage.setItem('annotation-session', JSON.stringify(session));
}

function loadSessionFromStorage() {
  const raw = localStorage.getItem('annotation-session');
  if (!raw) return null;
  try { return JSON.parse(raw); } catch { return null; }
}

function saveAnnotation(record) {
  const existing = localStorage.getItem('annotations') || '';
  localStorage.setItem('annotations', existing + JSON.stringify(record) + '\n');
}

function downloadAnnotations() {
  const data = localStorage.getItem('annotations') || '';
  const blob = new Blob([data], { type: 'application/x-ndjson' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'annotations.jsonl';
  a.click();
}

// ── Loading handlers ───────────────────────────────────────────────────────

function onLoadURIs(event) {
  const file = event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = (e) => {
    const lines = e.target.result.split('\n')
      .map(l => l.trim().replace(/^"|"$/g, ''))
      .filter(l => l.startsWith('at://'));
    if (lines.length === 0) { alert('No AT URIs found in file.'); return; }

    if (!confirm(`Found ${lines.length} posts (${lines.length * 3} annotation items total). Continue?`)) return;

    // Check for existing session
    const existing = loadSessionFromStorage();
    if (existing && existing.uris && existing.uris.length > 0) {
      if (!confirm(`Found existing session with ${completedItems(existing)} completed items. Start fresh? (Cancel to resume instead)`)) {
        session = existing;
        startAnnotation();
        return;
      }
    }

    session = buildSession(lines);
    saveSession();
    startAnnotation();
  };
  reader.readAsText(file);
}

// ── Annotation UI ──────────────────────────────────────────────────────────

function startAnnotation() {
  document.getElementById('setup-screen').style.display = 'none';
  const item = currentItem();
  if (!item) { showDone(); return; }
  // Prime lastPref to the current item's pref so the first item never triggers the modal
  lastPref = item.pref;
  document.getElementById('annotation-ui').style.display = 'block';
  renderItem(item);
}

function renderItem(item) {
  const total = totalItems();
  const done = completedItems();

  // Progress
  document.getElementById('progress-bar').style.width = `${(done / total) * 100}%`;

  // Preference
  document.getElementById('pref-text').textContent = PREFERENCES[item.pref];

  // Reset slider
  const slider = document.getElementById('score-slider');
  slider.value = 50;
  updateScoreDisplay(0.5);

  // Render post embed
  renderEmbed(item.uri);

  // Notify if preference changed
  if (item.pref !== lastPref && lastPref !== null) {
    alert(`Preference changed!\n\n${PREFERENCES[item.pref]}`);
  }
  lastPref = item.pref;

  // Start timer after any alert is dismissed
  itemStartTime = Date.now();
}

// Handle iframe height messages from embed.bsky.app
window.addEventListener('message', (event) => {
  if (event.origin !== 'https://embed.bsky.app') return;
  const { id, height } = event.data || {};
  if (!id || !height) return;
  const iframe = document.querySelector(`iframe[data-bluesky-id="${id}"]`);
  if (iframe) iframe.style.height = height + 'px';
});

function renderEmbed(uri) {
  const wrap = document.getElementById('post-wrap');
  wrap.className = '';

  const parts = uri.split('/');
  const did = parts[2];
  const rkey = parts[parts.length - 1];

  // Build the iframe directly — avoids embed.js entirely (embed.js breaks on localhost).
  const id = String(Math.random()).slice(2);
  const maxwidth = 402;
  const params = new URLSearchParams({ id, ref_url: encodeURIComponent(location.href), maxwidth });
  const src = `https://embed.bsky.app/embed/${did}/app.bsky.feed.post/${rkey}?${params}`;

  wrap.innerHTML = `
    <div id="post-embed-container">
      <iframe
        data-bluesky-id="${id}"
        src="${src}"
        width="100%"
        style="border:none;display:block;min-height:200px"
        frameborder="0"
        scrolling="no"
      ></iframe>
    </div>`;
}

function updateScoreDisplay(val) {
  document.getElementById('score-display').textContent = val.toFixed(2);
}

document.getElementById('score-slider').addEventListener('input', function () {
  updateScoreDisplay(this.value / 100);
});

function submitScore() {
  const btn = document.getElementById('submit-btn');
  btn.disabled = true;

  const item = currentItem();
  if (!item) { showDone(); return; }

  const score = parseFloat(document.getElementById('score-slider').value) / 100;
  const durationMs = Date.now() - itemStartTime;

  saveAnnotation({
    uri: item.uri,
    preference: item.pref,
    block: item.blockNum,
    group: item.group,
    score: Math.round(score * 100) / 100,
    durationMs,
    timestamp: new Date().toISOString(),
  });

  advance();
  const next = currentItem();
  if (!next) { showDone(); return; }
  renderItem(next);
  btn.disabled = false;
}

function showDone() {
  document.getElementById('annotation-ui').style.display = 'none';
  const total = session ? totalItems() : 0;
  document.getElementById('done-count').textContent =
    `All ${total} items annotated. Download your results below.`;
  document.getElementById('done-screen').style.display = 'block';
}

// ── Keyboard shortcuts ─────────────────────────────────────────────────────

document.addEventListener('keydown', (e) => {
  if (document.getElementById('annotation-ui').style.display === 'none') return;
  const slider = document.getElementById('score-slider');

  if (e.key === 'ArrowLeft') {
    e.preventDefault();
    slider.value = Math.max(0, parseInt(slider.value) - 10);
    updateScoreDisplay(slider.value / 100);
  } else if (e.key === 'ArrowRight') {
    e.preventDefault();
    slider.value = Math.min(100, parseInt(slider.value) + 10);
    updateScoreDisplay(slider.value / 100);
  } else if (e.key === 'Enter') {
    e.preventDefault();
    submitScore();
  }
});

// ── Auto-resume on load ────────────────────────────────────────────────────

window.addEventListener('load', () => {
  const saved = loadSessionFromStorage();
  if (saved) {
    session = saved;
    const done = completedItems(saved);
    const total = saved.blocks.reduce((s, b) => s + b.order.length, 0);
    if (done < total) {
      if (confirm(`Resume existing session? (${done}/${total} completed)`)) {
        startAnnotation();
      }
    }
  }
});
