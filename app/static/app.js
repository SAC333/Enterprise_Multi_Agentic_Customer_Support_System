/** Customer console — talks to FastAPI /api/chat, /api/approve, /api/events */

let thread = null;

const chat = document.querySelector('#chat');
const events = document.querySelector('#events');
const approval = document.querySelector('#approval');
const approvalText = document.querySelector('#approvalText');
const form = document.querySelector('#form');
const input = document.querySelector('#question');
const sendBtn = document.querySelector('#send');
const yesBtn = document.querySelector('#yes');
const noBtn = document.querySelector('#no');
const newBtn = document.querySelector('#new');

function bubble(text, cls) {
  const d = document.createElement('div');
  d.className = 'bubble ' + cls;
  d.textContent = text;
  chat.append(d);
  chat.scrollTop = chat.scrollHeight;
}

function apiErrorMessage(body, fallback) {
  const detail = body?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    return detail.map((x) => x.msg || JSON.stringify(x)).join('; ');
  }
  return fallback;
}

async function post(url, data) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  let j = {};
  try {
    j = await r.json();
  } catch {
    /* non-JSON body */
  }
  if (!r.ok) throw new Error(apiErrorMessage(j, r.statusText || 'Request failed'));
  return j;
}

function setBusy(busy) {
  input.disabled = busy;
  sendBtn.disabled = busy;
  sendBtn.textContent = busy ? 'Thinking…' : 'Send';
  yesBtn.disabled = busy;
  noBtn.disabled = busy;
}

async function refresh() {
  if (!thread) {
    events.textContent = 'Agent events will appear here.';
    return;
  }
  const r = await fetch('/api/events/' + encodeURIComponent(thread));
  if (!r.ok) {
    events.textContent = 'Could not load events.';
    return;
  }
  const rows = await r.json();
  events.replaceChildren();
  if (!rows.length) {
    events.textContent = 'No events yet for this case.';
    return;
  }
  rows.forEach((x) => {
    const d = document.createElement('div');
    d.className = 'event';
    const b = document.createElement('b');
    b.textContent = x.kind;
    const time = document.createElement('small');
    time.className = 'event-time';
    time.textContent = x.created_at || '';
    const body = document.createElement('small');
    body.textContent = JSON.stringify(x.detail);
    d.append(b, time, body);
    events.append(d);
  });
}

function render(x) {
  thread = x.thread_id;
  if (x.status === 'approval_required' && x.approval) {
    approval.classList.remove('hidden');
    const a = x.approval;
    approvalText.textContent =
      'Order ' + (a.order_id || '?') + ' · $' + a.amount + ' · ' + (a.reason || '');
    bubble('A human reviewer must approve this refund before we can continue.', 'ai');
  } else {
    approval.classList.add('hidden');
    if (x.answer != null && x.answer !== '') {
      bubble(String(x.answer), 'ai');
    }
  }
  refresh();
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const q = input.value.trim();
  if (!q) return;
  input.value = '';
  bubble(q, 'user');
  setBusy(true);
  try {
    render(await post('/api/chat', { question: q, thread_id: thread }));
  } catch (err) {
    bubble('Error: ' + err.message, 'ai');
  } finally {
    setBusy(false);
    input.focus();
  }
});

async function decide(approved) {
  if (!thread) {
    bubble('No active case to approve.', 'ai');
    return;
  }
  setBusy(true);
  try {
    render(await post('/api/approve', { thread_id: thread, approved }));
  } catch (err) {
    bubble('Error: ' + err.message, 'ai');
  } finally {
    setBusy(false);
  }
}

yesBtn.addEventListener('click', () => decide(true));
noBtn.addEventListener('click', () => decide(false));

newBtn.addEventListener('click', () => {
  thread = null;
  approval.classList.add('hidden');
  chat.replaceChildren();
  events.textContent = 'Agent events will appear here.';
  bubble('New case started. Try: “Where is ORD-1002?” or “Refund ORD-1002”.', 'ai');
  input.focus();
});