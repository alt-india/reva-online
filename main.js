// Same-origin proxy. The upstream endpoint lives in the LEAD_ENDPOINT environment
// variable on Vercel and is deliberately absent from this repository: a public
// client-side URL can be scraped and POSTed to directly, which is what issue #3
// was about. There is no client-side fallback by design -- the proxy is served
// from the same deployment as this page, so if it is unreachable the visitor is
// not on the page either, and a fallback would only re-expose the URL.
const LEAD_ENDPOINT = '/api/lead';
// every website enquiry hands off to Swathi on WhatsApp
const WA_NUMBER = "918951960141";
const WA_URL = 'https://wa.me/' + WA_NUMBER;

// Analytics. No-op until a GA4 id is configured, and never carries personal
// data -- no name, phone, email or city is ever sent as an event parameter.
const CONSENT_VERSION = window.CONSENT_VERSION || 'unversioned';

function track(event, params) {
  try { if (window.gtag) window.gtag('event', event, params || {}); } catch (err) { /* never break the form */ }
}

const $ = (q, el = document) => el.querySelector(q);
const $$ = (q, el = document) => [...el.querySelectorAll(q)];

/* ---------- header menus ---------- */
// Each heading in the bar is a button that shows the panel after it. Below
// 1024px the whole bar folds behind #menuToggle and the panels become an accordion.
const header = $('#siteHeader'), menu = $('#menu'), toggle = $('#menuToggle'), mbar = $('#mbar');
const wideMenu = matchMedia('(min-width:1024px)');
const navTops = $$('button[aria-controls]', menu);
const openTop = () => navTops.find(b => b.getAttribute('aria-expanded') === 'true');
const menuIsOpen = () => header.classList.contains('menu-open');

function showPanel(btn) {
  navTops.forEach(b => {
    b.setAttribute('aria-expanded', b === btn);
    document.getElementById(b.getAttribute('aria-controls')).hidden = b !== btn;
  });
  if (btn) track('menu_open', { panel: btn.getAttribute('aria-controls').replace('nav-', '') });
}
function setMenu(open) {
  header.classList.toggle('menu-open', open);
  toggle.setAttribute('aria-expanded', open);
  document.body.style.overflow = open ? 'hidden' : '';
  // The open menu covers the page, so nothing behind it should take focus.
  [...document.body.children].forEach(el => { if (el !== header) el.inert = open; });
}
// Closes whatever is open and returns the button that opened it, focused if asked.
function closeMenu(returnFocus) {
  const opener = menuIsOpen() ? toggle : openTop();
  if (!opener) return null;
  if (menuIsOpen()) setMenu(false);
  showPanel(null);
  if (returnFocus) opener.focus({ preventScroll: true });
  return opener;
}
toggle.addEventListener('click', () => { if (menuIsOpen()) closeMenu(); else setMenu(true); });
navTops.forEach(b => {
  b.addEventListener('click', () => showPanel(b === openTop() ? null : b));
  b.parentElement.addEventListener('focusout', e => {
    if (wideMenu.matches && e.relatedTarget && !b.parentElement.contains(e.relatedTarget)) showPanel(null);
  });
});
document.addEventListener('pointerdown', e => { if (!menuIsOpen() && !header.contains(e.target)) closeMenu(); });
$$('a', menu).forEach(a => a.addEventListener('click', () => closeMenu()));
wideMenu.addEventListener('change', () => closeMenu());

/* ---------- scroll behaviour ---------- */
const onScroll = () => {
  mbar && mbar.classList.toggle('show', scrollY > 500);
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
// True once the visitor picks a programme or sends one. Until then the field only
// holds our own guess, which must not carry over from one button to the next.
let programmeChosen = false;
prog.addEventListener('change', () => { programmeChosen = true; });

function trapFocus(e) {
  if (e.key !== 'Tab' || !modal.classList.contains('show')) return;
  const focusables = $$('a[href], button, input, select, textarea', modal)
    .filter(el => !el.disabled && el.tabIndex !== -1 && el.offsetParent !== null);
  if (!focusables.length) return;
  const first = focusables[0], last = focusables[focusables.length - 1];
  if (!modal.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
  else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
}

// Every way into the form comes through here, so each one is tracked, closes the
// menus and preselects the programme in the same way.
function openModal(opener) {
  const programme = opener.dataset.prog || document.body.dataset.prog || '';
  track('enquiry_open', { programme: programme || 'unspecified', cta: opener.textContent.trim().slice(0, 40) });
  // Reopening after a success or failure starts from the form, not the old result.
  showResult('form');
  clearErrors();
  // A trigger inside a menu closes with it, so focus returns to the menu's button.
  // Not activeElement: Safari does not focus a clicked link.
  modalOpener = closeMenu(true) || opener;
  // A button naming a programme always wins: it is the latest thing they chose.
  if (opener.dataset.prog) programmeChosen = false;
  if (!programmeChosen) prog.value = programme;
  modal.classList.add('show');
  $('.sheet', modal).scrollTop = 0;   // cannot be scrolled while hidden
  document.addEventListener('keydown', trapFocus);
  document.body.style.overflow = 'hidden';
  setTimeout(() => $('#name').focus({ preventScroll: true }), 150);
}
const closeModal = () => {
  document.removeEventListener('keydown', trapFocus);
  // Returning focus to whatever opened the modal is WCAG 2.4.3. Without it a
  // keyboard user was dropped back at the top of the document.
  if (modalOpener) modalOpener.focus({ preventScroll: true });
  modalOpener = null;
  // The prefilled messages hold the visitor's name, so they go when the form closes.
  $$('#waBtn, #failedWa').forEach(a => { a.href = WA_URL; });
  modal.classList.remove('show'); document.body.style.overflow = ''; };
$$('.js-enquire').forEach(b => b.addEventListener('click', e => { e.preventDefault(); openModal(b); }));

/* ---------- field errors ---------- */
// Each error element is empty until needed: aria-describedby reads its target
// even while hidden, so leftover text would be announced on a valid field.
function setError(control, errEl, message) {
  errEl.textContent = message;
  errEl.hidden = !message;
  control.classList.toggle('invalid', !!message);
  if (message) control.setAttribute('aria-invalid', 'true');
  else control.removeAttribute('aria-invalid');
}
const nameEl = $('#name'), nameErr = $('#nameErr');
const consentEl = $('#consent'), consentErr = $('#consentErr');
nameEl.addEventListener('input', () => { if (nameEl.value.trim()) setError(nameEl, nameErr, ''); });
consentEl.addEventListener('change', () => { if (consentEl.checked) setError(consentEl, consentErr, ''); });
function clearErrors() {
  setError(nameEl, nameErr, '');
  setError(consentEl, consentErr, '');
  hidePhoneError();
}
// Shows every problem at once and returns the controls to fix, in page order.
function invalidFields() {
  const bad = [];
  if (!nameEl.value.trim()) { setError(nameEl, nameErr, 'Enter your full name.'); bad.push(nameEl); }
  if (phoneValid(cleanPhone(phoneEl.value))) hidePhoneError();
  else bad.push(showPhoneError());
  if (!consentEl.checked) {
    setError(consentEl, consentErr, 'Please provide your consent so that a counsellor can contact you.');
    bad.push(consentEl);
  }
  return bad;
}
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
  if (d.length > max) d = d.replace(/^0+/, '');   // 0091..., 098...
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
    else if (opt.value === '91') phoneHint.textContent = '10-digit mobile number';
    else if (countryMin(opt) === countryMax(opt)) phoneHint.textContent = countryMin(opt) + '-digit mobile number';
    else phoneHint.textContent = 'mobile number';
  }
  if (!phoneErr.hidden) {
    if (phoneValid(phoneEl.value)) hidePhoneError(); else showPhoneError();
  }
}
// Returns the control at fault: the number, or the country list while it is unset.
function showPhoneError() {
  const control = countryOpt() ? phoneEl : ccMore;
  hidePhoneError();
  setError(control, phoneErr, phoneMessage());
  phoneBox.classList.toggle('invalid', control === phoneEl);
  phoneHint.hidden = true;   // the error repeats it, and swapping avoids a layout shift
  return control;
}
function hidePhoneError() {
  setError(phoneEl, phoneErr, '');
  setError(ccMore, phoneErr, '');
  phoneBox.classList.remove('invalid');
  phoneHint.hidden = false;
}
if (phoneEl) {
  phoneEl.addEventListener('input', () => {
    const d = cleanPhone(phoneEl.value);
    if (d !== phoneEl.value) phoneEl.value = d;
    if (phoneValid(d)) hidePhoneError();
  });
  phoneEl.addEventListener('blur', () => {
    const d = cleanPhone(phoneEl.value);
    if (phoneValid(d)) hidePhoneError();
    else if (d) showPhoneError();
  });
  // Take over the paste: maxlength would cut "+91 98765 43210" short before the
  // country code could be removed.
  phoneEl.addEventListener('paste', e => {
    const text = e.clipboardData && e.clipboardData.getData('text');
    if (!text) return;
    e.preventDefault();
    const typed = phoneEl.value;
    phoneEl.value = cleanPhone(typed.slice(0, phoneEl.selectionStart) + text + typed.slice(phoneEl.selectionEnd));
    if (phoneValid(phoneEl.value)) hidePhoneError();
  });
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
const showEmailHint = on => {
  emailHint.hidden = !on;
  if (on) emailEl.setAttribute('aria-describedby', 'emailHint');
  else emailEl.removeAttribute('aria-describedby');
};
if (emailEl && emailHint) {
  emailEl.addEventListener('blur', () => showEmailHint(!!emailEl.value.trim() && !emailLooksOk(emailEl.value)));
  emailEl.addEventListener('input', () => { if (emailLooksOk(emailEl.value)) showEmailHint(false); });
}

/* ---------- campaign attribution, kept for this tab only ---------- */
// Campaign tags sit on the landing URL and were lost as soon as the visitor
// opened another page. sessionStorage ends with the tab. Only these tags and the
// referring site's origin are kept, never form data or the rest of an address.
// api/lead.js holds the same list and drops anything else.
const ATTRIBUTION_KEY = 'reva_attribution';
const CAMPAIGN_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'utm_id',
  'utm_source_platform', 'utm_creative_format', 'utm_marketing_tactic', 'gclid', 'fbclid'];
// A tag holding a web address, a path, a parameter or an email address can carry
// something private, so it is ignored. api/lead.js does the same.
const PRIVATE_TAG = /^\s*\/|:\/\/|[@=]|[?#]\S|%(25)*(2f|3f|23|40|3d)/i;
function readAttribution() {
  let saved = {};
  try {
    const raw = JSON.parse(sessionStorage.getItem(ATTRIBUTION_KEY)) || {};
    [...CAMPAIGN_KEYS, 'referrer'].forEach(k => { if (typeof raw[k] === 'string' && (k === 'referrer' || !PRIVATE_TAG.test(raw[k]))) saved[k] = raw[k]; });
  } catch (err) { /* storage blocked or damaged: this page's values still apply */ }

  const here = {};
  const params = new URLSearchParams(location.search);
  CAMPAIGN_KEYS.forEach(k => { if (params.get(k) && !PRIVATE_TAG.test(params.get(k))) here[k] = params.get(k).slice(0, 500); });
  let referrer = '';
  try {
    const url = new URL(document.referrer);
    if (url.origin !== location.origin) referrer = url.origin;
  } catch (err) { /* no referrer */ }

  // A new campaign link replaces the whole set, so two campaigns never mix.
  if (Object.keys(here).length) saved = referrer ? { ...here, referrer } : here;
  else if (referrer && !Object.keys(saved).length) saved = { referrer };
  try { sessionStorage.setItem(ATTRIBUTION_KEY, JSON.stringify(saved)); } catch (err) { /* storage blocked */ }
  return saved;
}
const attribution = readAttribution();

$('#mClose').onclick = closeModal;
modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });
addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (modal.classList.contains('show')) closeModal(); else closeMenu(true);
});

/* ---------- submission ---------- */
// One id per distinct set of answers. Retrying unchanged answers repeats the id,
// so the receiver can recognise the same enquiry; correcting a detail gets a new
// one, because dropping the correction as a duplicate would lose it.
let submission = { answers: '', id: '' };
function submissionIdFor(answers) {
  if (answers !== submission.answers) {
    const random = crypto.getRandomValues(new Uint8Array(16));
    submission = { answers, id: [...random].map(b => b.toString(16).padStart(2, '0')).join('') };
  }
  return submission.id;
}

// What the visitor has filled in, without the honeypot.
function readAnswers(f) {
  const { hp_ref, ...answers } = Object.fromEntries(new FormData(f));
  const ccOpt = countryOpt();
  answers.name = answers.name.trim();
  answers.phone = cleanPhone(phoneEl.value);
  answers.cc = ccOpt ? ccOpt.value.replace(/\D/g, '') : '';
  answers.country = countryName(ccOpt);
  return answers;
}

let sending = false;
function setSending(btn, on) {
  const label = $('span', btn);
  sending = on;
  // aria-disabled, not disabled: a disabled button drops keyboard focus.
  btn.setAttribute('aria-disabled', on);
  if (on) btn.dataset.label = label.textContent;
  label.textContent = on ? 'Sending\u2026' : btn.dataset.label;
}

// The form, the failure panel and the thank-you panel replace one another, so
// the result cannot be missed below the form and only one submit button shows.
function showResult(name) {
  $('#formBody').style.display = name === 'form' ? '' : 'none';
  $('#failed').hidden = name !== 'failed';
  $('#ok').style.display = name === 'ok' ? 'block' : 'none';
  $('.sheet', modal).scrollTop = 0;
  // The button that had focus has gone. Moving focus also announces the result.
  if (name !== 'form' && modal.classList.contains('show')) $('#' + name).focus();
}
$('#failedEdit').addEventListener('click', () => { showResult('form'); nameEl.focus({ preventScroll: true }); });

// Fetch rather than sendBeacon: a beacon only confirms queueing, while fetch
// lets us tell an outage apart from a rejection. One retry covers a transient
// 5xx or a dropped connection; beyond that the student can try again or use the
// WhatsApp link in the failure panel.
async function sendLead(payload) {
  let status = 0;
  for (let attempt = 0; attempt < 2; attempt++) {
    const ac = new AbortController();
    const timer = setTimeout(() => ac.abort(), 12000);
    status = 0;
    try {
      const response = await fetch(LEAD_ENDPOINT, {
        method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: payload, keepalive: true, signal: ac.signal
      });
      status = response.status;
      // Only the proxy's own confirmation counts. A 204 is the honeypot, and a
      // login or network sign-in page can answer 200 with HTML.
      if (status === 200) {
        const body = await response.json().catch(() => null);
        return { delivered: !!body && body.ok === true, status };
      }
    } catch (err) { /* timeout or network failure */ }
    finally { clearTimeout(timer); }
    if (status && status < 500) break;   // a rejection, not an outage
  }
  return { delivered: false, status };
}

$('#lead').addEventListener('submit', async e => {
  e.preventDefault(); const f = e.target;
  if (sending) return;
  const button = $('#failed').hidden ? $('#leadSubmit') : $('#failedRetry');
  const bad = invalidFields();
  if (bad.length) {
    showResult('form');
    bad.forEach(el => track('enquiry_invalid', { field: el === ccMore ? 'country' : el.id }));
    // Centre the whole field, so its label and message are both visible.
    bad[0].focus({ preventScroll: true });
    bad[0].closest('.field, .consent').scrollIntoView({ block: 'center' });
    return;
  }

  // The honeypot is NOT handled here. Previously a filled field short-circuited
  // straight to the thank-you screen without sending anything, so a student
  // whose browser autofilled it was told a counsellor would call and their
  // enquiry was discarded. The server answers 204 and stores nothing, and that
  // is shown below as a failure.
  const answers = JSON.stringify(readAnswers(f));
  const data = { ...JSON.parse(answers), hp_ref: $('#hp_ref').value, submission_id: submissionIdFor(answers) };
  // The path only: a query string or fragment can carry something private. The
  // server adds the time.
  Object.assign(data, attribution, { source: 'reva-online-landing',
    page: location.origin + location.pathname, consent_version: CONSENT_VERSION });

  programmeChosen = true;
  setSending(button, true);
  const { delivered, status: lastStatus } = await sendLead(JSON.stringify(data));
  setSending(button, false);
  // The form can be closed while this waits. If it was reopened and changed, this
  // answer is about the old details, so what they are typing now is left alone.
  const changed = JSON.stringify(readAnswers(f)) !== answers;
  // The WhatsApp links hold the name, so they too are left alone then, and once closed.
  const linkable = modal.classList.contains('show') && !changed;
  // Build the WhatsApp fallback link first: it is the student's route through
  // whether the submission succeeded or failed.
  const waMsg = (prefix) => 'Hi, ' + prefix
    + (data.programme ? ' about the ' + data.programme + ' programme' : '')
    + '. My name is ' + data.name + '.';
  const waHref = (prefix) =>
    WA_URL + '?text=' + encodeURIComponent(waMsg(prefix));

  const wa = $('#waBtn');
  if (wa) {
    if (linkable) wa.href = waHref('I just submitted an enquiry on revaonline.in');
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
        why.textContent = 'Too many attempts were made in a short time. Please wait ten '
          + 'minutes and try again, or contact us on WhatsApp.';
      } else if (lastStatus >= 400 && lastStatus < 500) {
        why.textContent = 'Some details could not be accepted. Please review them and try '
          + 'again.';
      } else if (lastStatus === 204) {
        // Honeypot. Autofill is the likely cause for a real person, so empty the
        // field: a deliberate second press then goes through.
        $('#hp_ref').value = '';
        why.textContent = 'We could not confirm receipt of your enquiry. Your details have been '
          + 'retained. Please try again, or contact us on WhatsApp.';
      } else if (!navigator.onLine) {
        why.textContent = 'Your device appears to be offline. Your details have been retained. '
          + 'Please try again once you are connected.';
      } else {
        why.textContent = 'A technical error occurred on our side. Your details have been '
          + 'retained. Please try again.';
      }
    }
    const fwa = $('#failedWa');
    if (fwa && linkable) fwa.href = waHref('I tried to enquire on revaonline.in but the form did not go through');
    if (!changed) showResult('failed');
    track('enquiry_failed', { status: lastStatus || 0, programme: data.programme || 'unspecified' });
    return;   // the form stays filled in, so nothing the student typed is lost
  }

  track('enquiry_submit', { programme: data.programme || 'unspecified' });
  if (window.fbq) fbq('track', 'Lead');
  if (changed) return;
  showResult('ok');
  // Phones and laptops are shared: the next person must not find these details, or
  // a consent they did not give. After a failure everything is kept.
  f.reset();
  programmeChosen = false;
  syncCountry();
  clearErrors();
  showEmailHint(false);
  submission = { answers: '', id: '' };
});

/* ---------- elective and specialization tabs ---------- */
// On the MBA page the URL hash is the one record of which specialization is
// chosen. The heading, the links under it, the tabs and the table all follow it,
// so back, forward and shared links agree. MCA and BCA tabs only switch a table.
const specTitle = $('#specTitle');
const elTabs = $$('.el-tabs button');
function showElective(id) {
  const chosen = elTabs.find(b => b.dataset.t === id);
  const tab = chosen || elTabs[0];
  if (!tab) return;
  elTabs.forEach(b => {
    b.classList.toggle('on', b === tab);
    b.setAttribute('aria-selected', b === tab);
    b.tabIndex = b === tab ? 0 : -1;   // Tab reaches the chosen tab, arrows the others
  });
  $$('.el-pane').forEach(p => p.classList.toggle('on', p.dataset.t === tab.dataset.t));
  if (!specTitle) return;
  $$('.specs-inline a').forEach(a => a.classList.toggle('on', !!chosen && a.hash === '#' + id));
  specTitle.textContent = chosen ? chosen.textContent : 'Master of Business Administration';
}
function syncElective() {
  const id = location.hash.slice(1);
  // Other fragments, such as #curriculum, leave the choice alone.
  if (elTabs.some(b => b.dataset.t === id) || (!id && specTitle)) showElective(id);
}
elTabs.forEach((b, i) => {
  b.addEventListener('click', () => {
    const hash = '#' + b.dataset.t;
    if (specTitle && location.hash !== hash) history.pushState(null, '', hash);
    showElective(b.dataset.t);
  });
  b.addEventListener('keydown', e => {
    const last = elTabs.length - 1;
    const next = { ArrowRight: i === last ? 0 : i + 1, ArrowLeft: i === 0 ? last : i - 1, Home: 0, End: last }[e.key];
    if (next === undefined || e.altKey || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    const id = elTabs[next].dataset.t;
    // Replace, so arrowing past several tabs does not fill the Back button.
    if (specTitle) history.replaceState(null, '', '#' + id);
    showElective(id);
    elTabs[next].focus();
  });
});
addEventListener('hashchange', syncElective);
showElective(''); syncElective();
