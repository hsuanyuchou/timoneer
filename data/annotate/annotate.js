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

  // Render post (async; resets itemStartTime when post becomes visible)
  renderEmbed(item.uri);

  // Notify if preference changed
  if (item.pref !== lastPref && lastPref !== null) {
    alert(`Preference changed!\n\n${PREFERENCES[item.pref]}`);
  }
  lastPref = item.pref;

  itemStartTime = Date.now();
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

// ── AT Protocol Post Rendering ─────────────────────────────────────────────

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function formatRelativeTime(dateStr) {
  const now = Date.now();
  const then = new Date(dateStr).getTime();
  if (isNaN(then)) return '';
  const diff = Math.max(0, now - then);
  const secs = Math.floor(diff / 1000);
  if (secs < 60) return `${secs}s`;
  const mins = Math.floor(secs / 60);
  if (mins < 60) return `${mins}m`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours}h`;
  const days = Math.floor(hours / 24);
  if (days < 365) return `${days}d`;
  return new Date(dateStr).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

// Renders post text with facets (mentions, links, tags) as HTML.
// Facets use UTF-8 byte offsets; handles the JS UTF-16 vs UTF-8 mismatch.
function applyFacets(text, facets) {
  const encoder = new TextEncoder();
  const decoder = new TextDecoder();
  const bytes = encoder.encode(text);

  if (!facets || facets.length === 0) {
    return escapeHtml(text).replace(/\n/g, '<br>');
  }

  const sorted = [...facets].sort((a, b) => a.index.byteStart - b.index.byteStart);
  let html = '';
  let pos = 0;

  for (const facet of sorted) {
    const { byteStart, byteEnd } = facet.index;
    if (byteStart < pos) continue; // skip overlapping facets

    html += escapeHtml(decoder.decode(bytes.slice(pos, byteStart))).replace(/\n/g, '<br>');

    const segment = escapeHtml(decoder.decode(bytes.slice(byteStart, byteEnd)));
    const feature = facet.features && facet.features[0];

    if (feature && feature.$type === 'app.bsky.richtext.facet#link') {
      html += `<a class="bsky-link" href="${escapeHtml(feature.uri)}" target="_blank" rel="noopener noreferrer">${segment}</a>`;
    } else if (feature && feature.$type === 'app.bsky.richtext.facet#mention') {
      html += `<span class="bsky-mention">${segment}</span>`;
    } else if (feature && feature.$type === 'app.bsky.richtext.facet#tag') {
      html += `<span class="bsky-tag">${segment}</span>`;
    } else {
      html += segment;
    }

    pos = byteEnd;
  }

  html += escapeHtml(decoder.decode(bytes.slice(pos))).replace(/\n/g, '<br>');
  return html;
}

// ── DID / PDS resolution ───────────────────────────────────────────────────

// Fetches and caches DID documents to avoid redundant PLC lookups.
const _didDocCache = new Map();

async function resolveDidDoc(did) {
  if (_didDocCache.has(did)) return _didDocCache.get(did);
  let doc;
  if (did.startsWith('did:plc:')) {
    const res = await fetch(`https://plc.directory/${encodeURIComponent(did)}`);
    if (!res.ok) throw new Error(`PLC lookup failed for ${did}: ${res.status}`);
    doc = await res.json();
  } else if (did.startsWith('did:web:')) {
    const domain = did.slice('did:web:'.length);
    const res = await fetch(`https://${domain}/.well-known/did.json`);
    if (!res.ok) throw new Error(`DID web lookup failed for ${did}: ${res.status}`);
    doc = await res.json();
  } else {
    throw new Error(`Unsupported DID method: ${did}`);
  }
  _didDocCache.set(did, doc);
  return doc;
}

function extractPds(didDoc) {
  const svc = (didDoc.service || []).find(s => s.id === '#atproto_pds');
  return svc ? svc.serviceEndpoint : null;
}

function extractHandle(didDoc) {
  for (const aka of (didDoc.alsoKnownAs || [])) {
    if (aka.startsWith('at://')) return aka.slice('at://'.length);
  }
  return null;
}

function blobUrl(pds, did, cid) {
  return `${pds}/xrpc/com.atproto.sync.getBlob?did=${encodeURIComponent(did)}&cid=${encodeURIComponent(cid)}`;
}

// ── Raw PDS record normalization ───────────────────────────────────────────

// Converts a raw app.bsky.embed.* record (from getRecord) into the
// hydrated #view format used by the HTML builders.
function normalizeRawEmbed(pds, did, embed) {
  if (!embed) return null;
  const type = embed.$type;

  if (type === 'app.bsky.embed.images') {
    return {
      $type: 'app.bsky.embed.images#view',
      images: (embed.images || []).map(img => {
        const cid = img.image && img.image.ref && img.image.ref.$link;
        const url = cid ? blobUrl(pds, did, cid) : '';
        return { thumb: url, fullsize: url, alt: img.alt || '' };
      }),
    };
  }

  if (type === 'app.bsky.embed.external') {
    const ext = embed.external || {};
    const thumbCid = ext.thumb && ext.thumb.ref && ext.thumb.ref.$link;
    return {
      $type: 'app.bsky.embed.external#view',
      external: {
        uri: ext.uri || '',
        title: ext.title || '',
        description: ext.description || '',
        thumb: thumbCid ? blobUrl(pds, did, thumbCid) : null,
      },
    };
  }

  if (type === 'app.bsky.embed.record') {
    // Quoted post; fetching it would require another round-trip. Show a stub
    // with just the URI so the annotator knows there's a quote.
    const quoteUri = embed.record && embed.record.uri;
    return { $type: 'app.bsky.embed.record#view', record: { $type: 'app.bsky.embed.record#viewRecord', _stub: true, uri: quoteUri } };
  }

  if (type === 'app.bsky.embed.recordWithMedia') {
    return {
      $type: 'app.bsky.embed.recordWithMedia#view',
      media: embed.media ? normalizeRawEmbed(pds, did, embed.media) : null,
      record: { record: { $type: 'app.bsky.embed.record#viewRecord', _stub: true, uri: embed.record && embed.record.uri } },
    };
  }

  if (type === 'app.bsky.embed.video') {
    return { $type: 'app.bsky.embed.video#view' };
  }

  return null;
}

// Converts raw getRecord responses into the shape expected by buildPostCardHtml.
function normalizeRawPost(pds, did, rkey, postRec, profileRec, handle) {
  const value = postRec.value;
  const profile = profileRec ? (profileRec.value || {}) : {};
  const avatarCid = profile.avatar && profile.avatar.ref && profile.avatar.ref.$link;

  return {
    uri: `at://${did}/app.bsky.feed.post/${rkey}`,
    author: {
      did,
      handle: handle || did,
      displayName: profile.displayName || null,
      avatar: avatarCid ? blobUrl(pds, did, avatarCid) : null,
    },
    record: {
      text: value.text || '',
      facets: value.facets || null,
      createdAt: value.createdAt || '',
    },
    embed: value.embed ? normalizeRawEmbed(pds, did, value.embed) : null,
    indexedAt: value.createdAt || '',
  };
}

// ── Fetch functions ────────────────────────────────────────────────────────

// Falls back to PDS-level getRecord when the AppView won't serve the post
// (e.g. accounts with "require login to view" enabled).
async function fetchPostFallback(did, rkey) {
  const didDoc = await resolveDidDoc(did);
  const pds = extractPds(didDoc);
  if (!pds) throw new Error(`No PDS found for ${did}`);
  const handle = extractHandle(didDoc);

  const [postResult, profileResult] = await Promise.allSettled([
    fetch(`${pds}/xrpc/com.atproto.repo.getRecord?repo=${encodeURIComponent(did)}&collection=app.bsky.feed.post&rkey=${encodeURIComponent(rkey)}`).then(r => r.json()),
    fetch(`${pds}/xrpc/com.atproto.repo.getRecord?repo=${encodeURIComponent(did)}&collection=app.bsky.actor.profile&rkey=self`).then(r => r.json()),
  ]);

  const postRec = postResult.status === 'fulfilled' ? postResult.value : null;
  if (!postRec || postRec.error) throw new Error(`PDS fetch failed: ${postRec && postRec.error}`);

  const profileRec = profileResult.status === 'fulfilled' ? profileResult.value : null;
  return normalizeRawPost(pds, did, rkey, postRec, profileRec, handle);
}

// Primary fetch: tries AppView first; falls back to PDS on failure or empty result.
async function fetchPost(uri) {
  const parts = uri.split('/');
  const did = parts[2];
  const rkey = parts[parts.length - 1];

  try {
    const res = await fetch(`https://public.api.bsky.app/xrpc/app.bsky.feed.getPosts?uris=${encodeURIComponent(uri)}`);
    if (res.ok) {
      const data = await res.json();
      if (data.posts && data.posts.length > 0) return data.posts[0];
    }
  } catch (_) {
    // fall through to PDS fallback
  }

  return fetchPostFallback(did, rkey);
}

// ── HTML builders ──────────────────────────────────────────────────────────

function renderImagesHtml(images) {
  if (!images || images.length === 0) return '';
  const count = Math.min(images.length, 4);
  const gridClass = count === 1 ? 'bsky-images-1'
    : count === 2 ? 'bsky-images-2'
    : count === 3 ? 'bsky-images-3'
    : 'bsky-images-4';

  let html = `<div class="bsky-images ${gridClass}">`;
  for (let i = 0; i < count; i++) {
    const img = images[i];
    const src = img.thumb || img.fullsize || '';
    html += `<div class="bsky-image-wrap"><img src="${escapeHtml(src)}" alt="${escapeHtml(img.alt || '')}" loading="lazy"></div>`;
  }
  html += '</div>';
  return html;
}

function renderLinkCardHtml(external) {
  const { uri, title, description, thumb } = external;
  let domain = '';
  try { domain = new URL(uri).hostname.replace(/^www\./, ''); } catch { domain = uri; }
  const thumbHtml = thumb ? `<img src="${escapeHtml(thumb)}" alt="" class="bsky-card-thumb" loading="lazy">` : '';
  return `
    <a class="bsky-card" href="${escapeHtml(uri)}" target="_blank" rel="noopener noreferrer">
      ${thumbHtml}
      <div class="bsky-card-body">
        <div class="bsky-card-title">${escapeHtml(title || '')}</div>
        <div class="bsky-card-domain">${escapeHtml(domain)}</div>
        ${description ? `<div class="bsky-card-desc">${escapeHtml(description)}</div>` : ''}
      </div>
    </a>`;
}

function renderQuoteHtml(record) {
  if (!record) return '';

  if (record.$type === 'app.bsky.embed.record#viewNotFound') {
    return '<div class="bsky-quote bsky-quote-unavailable">Post not found</div>';
  }
  if (record.$type === 'app.bsky.embed.record#viewBlocked') {
    return '<div class="bsky-quote bsky-quote-unavailable">Blocked post</div>';
  }

  // Stub: we have the URI but didn't fetch it (PDS fallback path)
  if (record._stub) {
    const quoteUrl = record.uri ? (() => {
      const p = record.uri.split('/');
      return `https://bsky.app/profile/${encodeURIComponent(p[2])}/post/${encodeURIComponent(p[p.length - 1])}`;
    })() : null;
    return `<div class="bsky-quote bsky-quote-unavailable">Quoted post${quoteUrl ? ` — <a href="${escapeHtml(quoteUrl)}" target="_blank" rel="noopener noreferrer">view on Bluesky ↗</a>` : ''}</div>`;
  }

  if (record.$type !== 'app.bsky.embed.record#viewRecord') return '';

  const author = record.author || {};
  const value = record.value || {};
  const displayName = escapeHtml(author.displayName || author.handle || '');
  const handle = escapeHtml(author.handle || '');
  const avatarHtml = author.avatar
    ? `<img src="${escapeHtml(author.avatar)}" alt="" class="bsky-avatar bsky-avatar-sm">`
    : `<div class="bsky-avatar bsky-avatar-sm bsky-avatar-placeholder"></div>`;

  const textHtml = applyFacets(value.text || '', value.facets);
  // Render media embeds in quoted post but no further quote nesting
  const embedHtml = record.embeds && record.embeds.length > 0
    ? renderEmbedHtml(record.embeds[0], true)
    : '';

  return `
    <div class="bsky-quote">
      <div class="bsky-quote-header">
        ${avatarHtml}
        <span class="bsky-display-name">${displayName}</span>
        <span class="bsky-handle">@${handle}</span>
      </div>
      ${textHtml ? `<div class="bsky-post-text bsky-quote-text">${textHtml}</div>` : ''}
      ${embedHtml}
    </div>`;
}

// isQuote=true prevents recursive quote nesting
function renderEmbedHtml(embed, isQuote = false) {
  if (!embed) return '';
  const type = embed.$type;

  if (type === 'app.bsky.embed.images#view') {
    return renderImagesHtml(embed.images);
  }
  if (type === 'app.bsky.embed.external#view') {
    return renderLinkCardHtml(embed.external);
  }
  if (type === 'app.bsky.embed.record#view') {
    if (isQuote) return '';
    return renderQuoteHtml(embed.record);
  }
  if (type === 'app.bsky.embed.recordWithMedia#view') {
    const mediaHtml = embed.media ? renderEmbedHtml(embed.media, true) : '';
    const quoteHtml = isQuote ? '' : renderQuoteHtml(embed.record && embed.record.record);
    return mediaHtml + quoteHtml;
  }
  if (type === 'app.bsky.embed.video#view') {
    if (embed.thumbnail) {
      const aspect = embed.aspectRatio
        ? `${embed.aspectRatio.width} / ${embed.aspectRatio.height}`
        : '16 / 9';
      return `
        <div class="bsky-video-thumb" style="aspect-ratio:${aspect}">
          <img src="${escapeHtml(embed.thumbnail)}" alt="${escapeHtml(embed.alt || 'Video')}" loading="lazy">
          <div class="bsky-video-play">▶</div>
        </div>`;
    }
    return '<div class="bsky-video-placeholder">▶ Video</div>';
  }

  return '';
}

function buildPostCardHtml(post) {
  const author = post.author || {};
  const record = post.record || {};
  const uri = post.uri || '';

  const displayName = escapeHtml(author.displayName || author.handle || '');
  const handle = escapeHtml(author.handle || '');
  const timestamp = formatRelativeTime(record.createdAt || post.indexedAt || '');

  const avatarHtml = author.avatar
    ? `<img src="${escapeHtml(author.avatar)}" alt="" class="bsky-avatar">`
    : `<div class="bsky-avatar bsky-avatar-placeholder"></div>`;

  const textHtml = applyFacets(record.text || '', record.facets);
  const embedHtml = renderEmbedHtml(post.embed);

  const parts = uri.split('/');
  const postDid = parts[2] || '';
  const postRkey = parts[parts.length - 1] || '';
  const postUrl = `https://bsky.app/profile/${encodeURIComponent(postDid)}/post/${encodeURIComponent(postRkey)}`;

  return `
    <div class="bsky-post">
      <div class="bsky-post-header">
        ${avatarHtml}
        <div class="bsky-author-info">
          <span class="bsky-display-name">${displayName}</span>
          <span class="bsky-handle">@${handle}</span>
          ${timestamp ? `<span class="bsky-dot">·</span><span class="bsky-timestamp">${timestamp}</span>` : ''}
        </div>
      </div>
      ${textHtml ? `<div class="bsky-post-text">${textHtml}</div>` : ''}
      ${embedHtml}
      <div class="bsky-post-footer">
        <a href="${escapeHtml(postUrl)}" target="_blank" rel="noopener noreferrer" class="bsky-footer-link">Open in Bluesky ↗</a>
      </div>
    </div>`;
}

// ── Embed renderer ─────────────────────────────────────────────────────────

async function renderEmbed(uri) {
  const wrap = document.getElementById('post-wrap');
  wrap.innerHTML = '<div class="bsky-loading">Loading…</div>';

  try {
    const post = await fetchPost(uri);
    // Guard against stale renders when the user advances quickly
    const current = currentItem();
    if (current && current.uri !== uri) return;
    wrap.innerHTML = buildPostCardHtml(post);
    itemStartTime = Date.now(); // timer starts when post is visible
  } catch (err) {
    const current = currentItem();
    if (current && current.uri !== uri) return;

    const parts = uri.split('/');
    const did = parts[2] || '';
    const rkey = parts[parts.length - 1] || '';
    const postUrl = `https://bsky.app/profile/${encodeURIComponent(did)}/post/${encodeURIComponent(rkey)}`;
    wrap.innerHTML = `
      <div class="bsky-error">
        <p>Could not load post.</p>
        <a href="${escapeHtml(postUrl)}" target="_blank" rel="noopener noreferrer">Open in Bluesky ↗</a>
      </div>`;
    itemStartTime = Date.now();
  }
}
