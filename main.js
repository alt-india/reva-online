// Same-origin proxy. The upstream endpoint lives in the LEAD_ENDPOINT environment
// variable on Vercel and is deliberately absent from this repository: a public
// client-side URL can be scraped and POSTed to directly, which is what issue #3
// was about. There is no client-side fallback by design -- the proxy is served
// from the same deployment as this page, so if it is unreachable the visitor is
// not on the page either, and a fallback would only re-expose the URL.
const LEAD_ENDPOINT = '/api/lead';
// every website enquiry hands off to Swathi on WhatsApp
const WA_NUMBER = "918951960141";

// Analytics. No-op until a GA4 id is configured, and never carries personal
// data -- no name, phone, email or city is ever sent as an event parameter.
const CONSENT_VERSION = window.CONSENT_VERSION || 'unversioned';

function track(event, params) {
  try { if (window.gtag) window.gtag('event', event, params || {}); } catch (err) { /* never break the form */ }
}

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
  track('menu_open', { panel: panel });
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
  const img = $('img', preview);
  const meta = $('.pmeta', preview);
  const title = $('.ptitle', preview);
  const desc = $('.ptitle + p', preview);
  const btn = $('.btn', preview);
  if (img) img.src = a.dataset.img || '';
  if (meta) meta.textContent = a.dataset.meta || '';
  if (title) title.textContent = a.dataset.title || '';
  if (desc) desc.textContent = a.dataset.desc || '';
  if (btn) btn.href = a.getAttribute('href') || '#';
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
$$('.rv').forEach((el, i) => {
  if (el.getBoundingClientRect().top < innerHeight) return;
  el.classList.add('will-reveal');
  el.style.transitionDelay = (i % 3) * 80 + 'ms';
  io.observe(el);
});

/* ---------- enquiry modal ---------- */
const modal = $('#modal'), prog = $('#programme');
let modalOpener = null;

function trapFocus(e) {
  if (e.key !== 'Tab' || !modal.classList.contains('show')) return;
  const focusables = $$('a[href], button, input, select, textarea', modal)
    .filter(el => !el.disabled && el.tabIndex !== -1 && el.offsetParent !== null);
  if (!focusables.length) return;
  const first = focusables[0], last = focusables[focusables.length - 1];
  if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
}

function openModal(p) {
  // Reset panels: reopening after a success or failure previously showed the
  // stale result instead of a fresh form.
  const fb = $('#formBody'), okp = $('#ok'), fp = $('#failed');
  if (fb) fb.style.display = '';
  if (okp) okp.style.display = 'none';
  if (fp) fp.hidden = true;
  modalOpener = document.activeElement;
  if (p) prog.value = p;
  modal.classList.add('show');
  document.addEventListener('keydown', trapFocus);
  document.body.style.overflow = 'hidden';
  setTimeout(() => $('#name').focus({ preventScroll: true }), 150);
}
const closeModal = () => {
  document.removeEventListener('keydown', trapFocus);
  // Returning focus to whatever opened the modal is WCAG 2.4.3. Without it a
  // keyboard user was dropped back at the top of the document.
  if (modalOpener && typeof modalOpener.focus === 'function') {
    try { modalOpener.focus({ preventScroll: true }); } catch (err) { /* element gone */ }
  }
  modalOpener = null;
  modal.classList.remove('show'); document.body.style.overflow = mega.classList.contains('show') ? 'hidden' : ''; };
$$('.js-enquire').forEach(b => b.addEventListener('click', e => {
  track('enquiry_open', {
    programme: b.dataset.prog || document.body.dataset.prog || 'unspecified',
    cta: (b.textContent || '').trim().slice(0, 40)
  });
  e.preventDefault();
  if (mega.classList.contains('show')) closeMega();
  if (isMobile()) setTabs(false);
  openModal(b.dataset.prog || document.body.dataset.prog);
}));
/* ---------- mobile number: country code + digits only, inline error ---------- */
const phoneEl = $('#phone'), phoneErr = $('#phoneErr'), phoneHint = $('#phoneHint');
const ccEl = $('#cc'), ccMore = $('#ccMore');
const phoneBox = $('#phoneBox');
const countryOpt = () => {
  if (!ccEl) return null;
  let opt = ccEl.selectedOptions[0];
  if (opt && opt.value === 'other') opt = (ccMore && ccMore.value) ? ccMore.selectedOptions[0] : null;
  return opt && opt.value && opt.value !== 'other' ? opt : null;
};
const countryName = opt => (opt && opt.dataset.name) || 'this country';
const countryMin = opt => parseInt((opt && opt.dataset.min) || '6', 10);
const countryMax = opt => parseInt((opt && opt.dataset.max) || '12', 10);
const cleanPhone = v => {
  const opt = countryOpt();
  const cc = opt ? opt.value.replace(/\D/g, '') : '91';
  const max = countryMax(opt);
  let d = String(v || '').replace(/\D/g, '');
  if (d.length > max && cc && d.indexOf(cc) === 0) d = d.slice(cc.length);
  if (d.length > max && d.charAt(0) === '0') d = d.slice(1);
  return d.slice(0, max);
};
const phoneValid = d => {
  const opt = countryOpt();
  if (!opt) return false;
  if (d.length < countryMin(opt) || d.length > countryMax(opt)) return false;
  const start = opt.dataset.start;
  return start ? new RegExp('^' + start).test(d) : true;
};
function phoneMessage() {
  const opt = countryOpt();
  if (!opt) return 'Choose a country code.';
  if (opt.value === '91') return 'Enter a 10-digit number starting with 6-9.';
  const mn = countryMin(opt), mx = countryMax(opt);
  return 'Enter a valid ' + (mn === mx ? mn + '-digit ' : '') + 'mobile number for ' + countryName(opt) + '.';
}
function syncCountry() {
  const opt = countryOpt();
  if (ccMore) ccMore.hidden = !(ccEl && ccEl.value === 'other');
  if (phoneEl) {
    phoneEl.maxLength = opt ? countryMax(opt) : 12;
    const mn = countryMin(opt), mx = countryMax(opt);
    phoneEl.placeholder = '';
    phoneEl.value = cleanPhone(phoneEl.value);
  }
  if (phoneHint) {
    if (!opt) phoneHint.textContent = 'mobile number';
    else if (opt.value === '91') phoneHint.textContent = '10 digit mobile number';
    else if (countryMin(opt) === countryMax(opt)) phoneHint.textContent = countryMin(opt) + ' digit mobile number';
    else phoneHint.textContent = 'mobile number';
  }
  if (phoneErr && !phoneErr.hidden) phoneErr.textContent = phoneMessage();
}
function showPhoneError(focus = true) {
  if (!phoneErr) return;
  phoneErr.textContent = phoneMessage();
  phoneErr.hidden = false;
  phoneEl.classList.add('invalid');
  if (phoneBox) phoneBox.classList.add('invalid');
  phoneEl.setAttribute('aria-invalid', 'true');
  if (focus) phoneEl.focus({ preventScroll: false });
}
function hidePhoneError() {
  if (!phoneErr) return;
  phoneErr.hidden = true;
  phoneEl.classList.remove('invalid');
  if (phoneBox) phoneBox.classList.remove('invalid');
  phoneEl.removeAttribute('aria-invalid');
}
if (phoneEl) {
  phoneEl.addEventListener('input', () => {
    const d = cleanPhone(phoneEl.value);
    if (d !== phoneEl.value) phoneEl.value = d;
    if (phoneValid(d)) hidePhoneError();
  });
  phoneEl.addEventListener('blur', () => {
    const d = cleanPhone(phoneEl.value);
    if (d && !phoneValid(d)) showPhoneError(false);
    else hidePhoneError();
  });
  phoneEl.addEventListener('paste', () => setTimeout(() => {
    const d = cleanPhone(phoneEl.value);
    if (d !== phoneEl.value) phoneEl.value = d;
  }, 0));
}
if (ccEl) ccEl.addEventListener('change', syncCountry);
if (ccMore) ccMore.addEventListener('change', syncCountry);
if (phoneHint && ccEl) syncCountry();

/* ---------- email: soft hint only, never blocks a lead with a good phone ---------- */
const emailEl = $('#email'), emailHint = $('#emailHint');
const emailLooksOk = v => {
  const s = String(v || '').trim();
  if (!s || /\s/.test(s)) return false;
  const parts = s.split('@');
  if (parts.length !== 2) return false;
  const local = parts[0], domain = parts[1];
  if (!local || !domain || local.length > 64 || domain.length > 255) return false;
  if (/^\.|\.$|\.\./.test(local)) return false;
  if (!/^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+$/.test(local)) return false;
  if (!/^[A-Za-z0-9.-]+$/.test(domain)) return false;
  if (/^\.|\.$|\.\.|^-|-$/.test(domain)) return false;
  const labels = domain.split('.');
  return labels.length > 1 && /^[A-Za-z]{2,24}$/.test(labels[labels.length - 1]);
};
if (emailEl && emailHint) {
  emailEl.addEventListener('blur', () => {
    emailHint.hidden = !emailEl.value.trim() || emailLooksOk(emailEl.value);
  });
  emailEl.addEventListener('input', () => { if (emailLooksOk(emailEl.value)) emailHint.hidden = true; });
}

$('#mClose').onclick = closeModal;
modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
addEventListener('keydown', e => { if (e.key === 'Escape') { closeModal(); closeMega(); } });

$('#lead').addEventListener('submit', async e => {
  e.preventDefault(); const f = e.target;
  const failedPanel = $('#failed');
  if (failedPanel) failedPanel.hidden = true;
  const phoneDigits = cleanPhone(f.querySelector('#phone').value);
  const ccOpt = countryOpt();
  // never block the submit: the endpoint decides whether a lead is reachable
  if (ccOpt && phoneValid(phoneDigits)) hidePhoneError();
  const consentEl = f.querySelector('#consent');
  if (consentEl && !consentEl.checked) { consentEl.reportValidity(); track('enquiry_invalid', { field: 'consent' }); return; }
  const data = Object.fromEntries(new FormData(f));
  // honeypot: real people never fill this, bots usually do
  // The honeypot is NOT handled here. Previously a filled field short-circuited
  // straight to the thank-you screen without sending anything, so a student
  // whose browser autofilled it was told a counsellor would call and their
  // enquiry was discarded. The server absorbs honeypot hits instead, which
  // still tells a bot nothing while keeping humans on a real code path.
  data.phone = phoneDigits;
  data.cc = ccOpt ? ccOpt.value.replace(/\D/g, '') : '91';
  data.country = ccOpt ? countryName(ccOpt) : '';
  Object.assign(data, { source: 'reva-online-landing', page: location.href,
                      ts: new Date().toISOString(), consent_version: CONSENT_VERSION });
  new URLSearchParams(location.search).forEach((v, k) => { if (k.startsWith('utm_') || k === 'fbclid' || k === 'gclid') data[k] = v; });

  const payload = JSON.stringify(data);
  const type = 'text/plain;charset=utf-8';
  const request = { method: 'POST', headers: { 'Content-Type': type }, body: payload, keepalive: true };
  // Fetch rather than sendBeacon: a beacon only confirms queueing, while fetch
  // lets us tell an outage apart from a rejection. One retry covers a transient
  // 5xx or a dropped connection; beyond that the WhatsApp path below is the
  // student's route through, and it is shown either way.
  let delivered = false;
  let lastStatus = 0;
  for (let attempt = 0; attempt < 2 && !delivered; attempt++) {
    try {
      const ac = new AbortController();
      const timer = setTimeout(() => ac.abort(), 12000);
      let response;
      try {
        response = await fetch(LEAD_ENDPOINT, { ...request, signal: ac.signal });
      } finally {
        clearTimeout(timer);
      }
      lastStatus = response.status;
      if (response.ok || response.status === 204) { delivered = true; break; }
      if (response.status < 500) break;   // 4xx is a rejection, not an outage
    } catch (err) { /* network failure -- retry once */ }
  }
  // Build the WhatsApp fallback link first: it is the student's route through
  // whether the submission succeeded or failed.
  const waMsg = (prefix) => 'Hi, ' + prefix
    + (data.programme ? ' about the ' + data.programme + ' programme' : '')
    + '. My name is ' + data.name + '.';
  const waHref = (prefix) =>
    'https://wa.me/' + WA_NUMBER + '?text=' + encodeURIComponent(waMsg(prefix));

  const wa = $('#waBtn');
  if (wa) {
    wa.href = waHref('I just submitted an enquiry on onlinereva.in');
    if (!wa.dataset.tracked) {
      wa.dataset.tracked = '1';
      wa.addEventListener('click', () => track('whatsapp_click', { from: 'success' }));
    }
  }

  if (!delivered) {
    // Previously this only logged, then showed the thank-you screen anyway, so a
    // student whose enquiry was rejected or lost was told a counsellor would
    // call. They waited for a call that was never coming, and a Lead conversion
    // fired for an enquiry nobody received.
    const why = $('#failedWhy');
    if (why) {
      if (lastStatus === 429) {
        why.textContent = 'That is a few attempts in a short time. Please wait a couple of '
          + 'minutes and try again, or message us on WhatsApp and we will pick it up there.';
      } else if (lastStatus >= 400 && lastStatus < 500) {
        why.textContent = 'Some details could not be accepted. Please check your mobile number '
          + 'and email, then try again.';
      } else {
        why.textContent = 'Something went wrong on our side. Your details are still in the '
          + 'form, so you can try again.';
      }
    }
    const fwa = $('#failedWa');
    if (fwa) fwa.href = waHref('I tried to enquire on onlinereva.in but the form did not go through');
    const failed = $('#failed');
    if (failed) failed.hidden = false;
    track('enquiry_failed', { status: lastStatus || 0, programme: data.programme || 'unspecified' });
    return;   // the form stays filled in, so nothing the student typed is lost
  }

  $('#formBody').style.display = 'none'; $('#ok').style.display = 'block';
  track('enquiry_submit', { programme: data.programme || 'unspecified' });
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
  $$('.el-tabs button').forEach(b => { b.classList.toggle('on', b === btn); b.setAttribute('aria-pressed', b === btn); });
  // On phones the tabs scroll sideways; bring the chosen one into the row.
  const row = btn.parentNode;
  row.scrollLeft += btn.getBoundingClientRect().left - row.getBoundingClientRect().left - 18;
  $$('.el-pane').forEach(p => p.classList.toggle('on', p.dataset.t === id));
}
$$('.el-tabs button').forEach(b => b.addEventListener('click', () => elTab(b.dataset.t)));
const syncSpecTab = () => { if (location.hash) elTab(location.hash.slice(1)); };
addEventListener('hashchange', syncSpecTab); syncSpecTab();
