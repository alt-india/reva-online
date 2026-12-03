// Set this to your CRM / webhook URL. Leads are POSTed as JSON.
const LEAD_ENDPOINT = "";

const $ = (q, el = document) => el.querySelector(q);
const $$ = (q, el = document) => [...el.querySelectorAll(q)];
const isMobile = () => matchMedia('(max-width:900px)').matches;

/* ---------- side tabs ---------- */
const mbar = $('#mbar'), side = $('#sideNav'), toggle = $('#menuToggle'), scrim = $('#scrim'), mega = $('#mega');
let userToggled = false;
const setTabs = open => {
  side.classList.toggle('closed', !open);
  toggle.setAttribute('aria-expanded', open);
  scrim.classList.toggle('show', open && isMobile() && !mega.classList.contains('show'));
};
setTabs(!isMobile());
toggle.addEventListener('click', () => {
  userToggled = true;
  if (mega.classList.contains('show')) { closeMega(); return; }
  setTabs(side.classList.contains('closed'));
});
scrim.addEventListener('click', () => setTabs(false));

/* ---------- mega menu ---------- */
const markTab = panel => $$('.side-nav>li').forEach(li => {
  const on = li.dataset.panel === panel;
  li.classList.toggle('active', on);
  $('.tab', li).setAttribute('aria-expanded', on);
});
function openMega(panel = 'programmes') {
  showPanel(panel);
  mega.classList.add('show');
  document.body.style.overflow = 'hidden';
  scrim.classList.remove('show');
  setTabs(!isMobile());
}
function closeMega() {
  mega.classList.remove('show');
  document.body.style.overflow = '';
  markTab(null);
  if (isMobile()) setTabs(false);
}
function showPanel(panel) {
  $$('.mega-nav button').forEach(b => b.classList.toggle('on', b.dataset.panel === panel));
  $$('.panel').forEach(p => p.classList.toggle('on', p.dataset.panel === panel));
  markTab(panel);
}
$$('.side-nav>li').forEach(li => $('.tab', li).addEventListener('click', () => {
  const panel = li.dataset.panel;
  if (panel === 'apply') { closeMega(); openModal(); return; }
  if (mega.classList.contains('show') && li.classList.contains('active')) closeMega();
  else openMega(panel);
}));
$$('.mega-nav button').forEach(b => b.addEventListener('click', () => showPanel(b.dataset.panel)));
$('#megaClose').addEventListener('click', closeMega);
$$('.js-menu').forEach(a => a.addEventListener('click', e => { e.preventDefault(); openMega(a.dataset.panel || 'programmes'); }));
$$('.mega a[href]:not(.js-enquire)').forEach(a => a.addEventListener('click', () => closeMega()));

// programmes panel: level tabs + live preview
const preview = $('#pPreview');
function setPreview(a) {
  if (!a || !preview) return;
  $$('.avail a').forEach(x => x.classList.toggle('on', x === a));
  $('img', preview).src = a.dataset.img;
  $('.pmeta', preview).textContent = a.dataset.meta;
  $('h3', preview).textContent = a.dataset.title;
  $('p', preview).textContent = a.dataset.desc;
  $('.btn', preview).href = a.getAttribute('href');
}
$$('.levels button').forEach(b => b.addEventListener('click', () => {
  $$('.levels button').forEach(x => x.classList.toggle('on', x === b));
  $$('.avail .list').forEach(l => l.classList.toggle('on', l.dataset.level === b.dataset.level));
  setPreview($(`.avail .list[data-level="${b.dataset.level}"] a`));
}));
$$('.avail a').forEach(a => {
  a.addEventListener('mouseenter', () => { if (!isMobile()) setPreview(a); });
  a.addEventListener('focus', () => setPreview(a));
});
setPreview($('.avail .list.on a'));

/* ---------- scroll behaviour ---------- */
const onScroll = () => {
  const y = scrollY;
  mbar && mbar.classList.toggle('show', y > 500);
  if (!isMobile() && !userToggled && !mega.classList.contains('show')) {
    const open = y < innerHeight * .6;
    if (open === side.classList.contains('closed')) setTabs(open);
  }
};
addEventListener('scroll', onScroll, { passive: true }); onScroll();

/* ---------- reveal ---------- */
const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .12, rootMargin: '0px 0px -40px 0px' });
$$('.rv').forEach((el, i) => { el.style.transitionDelay = (i % 3) * 80 + 'ms'; io.observe(el); });

/* ---------- enquiry modal ---------- */
const modal = $('#modal'), prog = $('#programme');
function openModal(p) {
  if (p) prog.value = p;
  modal.classList.add('show');
  document.body.style.overflow = 'hidden';
  setTimeout(() => $('#name').focus({ preventScroll: true }), 150);
}
const closeModal = () => { modal.classList.remove('show'); document.body.style.overflow = mega.classList.contains('show') ? 'hidden' : ''; };
$$('.js-enquire').forEach(b => b.addEventListener('click', e => {
  e.preventDefault();
  if (mega.classList.contains('show')) closeMega();
  if (isMobile()) setTabs(false);
  openModal(b.dataset.prog || document.body.dataset.prog);
}));
$('#mClose').onclick = closeModal;
modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
addEventListener('keydown', e => { if (e.key === 'Escape') { closeModal(); closeMega(); } });

$('#lead').addEventListener('submit', async e => {
  e.preventDefault(); const f = e.target;
  if (!f.checkValidity()) { f.reportValidity(); return; }
  const data = Object.fromEntries(new FormData(f));
  Object.assign(data, { source: 'reva-online-landing', page: location.href, ts: new Date().toISOString() });
  new URLSearchParams(location.search).forEach((v, k) => { if (k.startsWith('utm_') || k === 'fbclid' || k === 'gclid') data[k] = v; });
  if (LEAD_ENDPOINT) { try { await fetch(LEAD_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) }); } catch (err) { console.error(err); } }
  else console.log('Lead (no endpoint set):', data);
  $('#formBody').style.display = 'none'; $('#ok').style.display = 'block';
  if (window.fbq) fbq('track', 'Lead');
});

/* ---------- MBA specialisation from URL hash ---------- */
const specTitle = $('#specTitle');
function applySpec() {
  if (!specTitle) return;
  const a = $(`.specs-inline a[href="${location.hash}"]`);
  $$('.specs-inline a').forEach(x => x.classList.toggle('on', x === a));
  specTitle.textContent = a ? 'MBA – ' + a.textContent : 'Master of Business Administration';
}
addEventListener('hashchange', applySpec); applySpec();

/* ---------- elective / specialisation tabs ---------- */
function elTab(id) {
  const btn = $(`.el-tabs button[data-t="${id}"]`); if (!btn) return;
  $$('.el-tabs button').forEach(b => b.classList.toggle('on', b === btn));
  $$('.el-pane').forEach(p => p.classList.toggle('on', p.dataset.t === id));
}
$$('.el-tabs button').forEach(b => b.addEventListener('click', () => elTab(b.dataset.t)));
const syncSpecTab = () => { if (location.hash) elTab(location.hash.slice(1)); };
addEventListener('hashchange', syncSpecTab); syncSpecTab();
