/* Sample automation demo on the homepage.
   One message comes in, AI reads it, a person approves, it is delivered.
   All data here is made up and labelled as a sample on the page. */
(function () {
  'use strict';
  var root = document.getElementById('flow-demo');
  if (!root) return;

  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var STEP_MS = calm ? 150 : 650;

  var SAMPLES = {
    invoice: {
      label: 'Supplier invoice',
      from: 'accounts@northwind-supplies.example',
      subject: 'Invoice INV-2041 for November',
      body: 'Hello, please find our invoice for 120 cartons delivered on 28 November. Total ₹48,600, due by 20 December.',
      fields: [['Type', 'Invoice'], ['Supplier', 'Northwind Supplies'], ['Amount', '₹48,600'], ['Due', '20 Dec 2026']],
      confidence: 96,
      reason: 'Amount is over ₹25,000, so a person approves it.',
      dest: 'sheet',
      done: 'Added to the accounts sheet. Payment reminder set for 18 Dec.'
    },
    lead: {
      label: 'Sales lead',
      from: 'priya@brightlane.example',
      subject: 'Quote for a booking app',
      body: 'We run three salons in Pune and want customers to book and pay online. Could you share a rough plan?',
      fields: [['Type', 'New lead'], ['Company', 'Brightlane Salons'], ['Need', 'Booking app'], ['Size', '3 locations']],
      confidence: 91,
      reason: 'New lead, so a person confirms who follows up.',
      dest: 'crm',
      done: 'Lead created in the CRM. Sales team notified.'
    },
    support: {
      label: 'Support request',
      from: 'ravi.k@mail.example',
      subject: 'Cannot log in since yesterday',
      body: 'I reset my password twice but the app still says my account is locked. I have a client meeting tomorrow.',
      fields: [['Type', 'Support'], ['Area', 'Login'], ['Urgency', 'High'], ['Customer', 'Ravi K.']],
      confidence: 72,
      reason: 'Confidence is below 80%, so a person reviews it.',
      dest: 'desk',
      done: 'Ticket opened in the help desk as high priority.'
    }
  };

  var $ = function (sel) { return root.querySelector(sel); };
  var $$ = function (sel) { return Array.prototype.slice.call(root.querySelectorAll(sel)); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };

  var state = { key: 'invoice', run: 0, t0: 0, busy: false };
  var runBtn = $('[data-run]'), approveBtn = $('[data-approve]'), status = $('[data-status]'), log = $('[data-log]');
  var steps = $$('[data-step]');

  function setStatus(text, tone) {
    status.textContent = text;
    status.setAttribute('data-tone', tone || 'idle');
  }

  function addLog(text) {
    var secs = state.t0 ? ((performance.now() - state.t0) / 1000).toFixed(1) : '0.0';
    var li = document.createElement('li');
    li.innerHTML = '<time>+' + secs + 's</time><span>' + esc(text) + '</span>';
    log.appendChild(li);
    log.scrollTop = log.scrollHeight;
  }

  function setStep(name, phase) {
    steps.forEach(function (s) {
      if (s.getAttribute('data-step') === name) {
        s.setAttribute('data-phase', phase);
        if (phase === 'active') s.setAttribute('aria-current', 'step'); else s.removeAttribute('aria-current');
      }
    });
  }

  function renderMessage() {
    var d = SAMPLES[state.key];
    $('[data-msg-from]').textContent = d.from;
    $('[data-msg-subject]').textContent = d.subject;
    $('[data-msg-body]').textContent = d.body;
  }

  function reset() {
    state.run++; state.busy = false; state.t0 = 0;
    steps.forEach(function (s) { s.setAttribute('data-phase', 'waiting'); s.removeAttribute('aria-current'); });
    $('[data-fields]').innerHTML = '';
    $('[data-confidence]').textContent = '';
    $('[data-reason]').textContent = '';
    approveBtn.hidden = true;
    $$('[data-dest]').forEach(function (d) { d.removeAttribute('data-lit'); });
    log.innerHTML = '';
    runBtn.disabled = false;
    runBtn.querySelector('.label').textContent = 'Run the workflow';
    setStatus('Ready', 'idle');
    renderMessage();
  }

  function wait(ms, run) {
    return new Promise(function (resolve, reject) {
      setTimeout(function () { if (run !== state.run) reject(); else resolve(); }, ms);
    });
  }

  function start() {
    if (state.busy) return;
    var d = SAMPLES[state.key];
    var run = state.run;
    state.busy = true; state.t0 = performance.now();
    runBtn.disabled = true;
    setStatus('Running', 'run');
    setStep('receive', 'active');
    if (window.innerWidth < 900) {
      var list = root.querySelector('.flow-steps');
      if (list && list.getBoundingClientRect().top > window.innerHeight * 0.6) list.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
    }
    addLog('Message received from ' + d.from);
    wait(STEP_MS, run).then(function () {
      setStep('receive', 'done');
      setStep('read', 'active');
      addLog('AI is reading the message');
      var box = $('[data-fields]');
      return d.fields.reduce(function (p, f) {
        return p.then(function () {
          return wait(STEP_MS / 2.5, run).then(function () {
            var row = document.createElement('div');
            row.className = 'flow-field';
            row.innerHTML = '<dt>' + esc(f[0]) + '</dt><dd>' + esc(f[1]) + '</dd>';
            box.appendChild(row);
          });
        });
      }, Promise.resolve());
    }).then(function () {
      return wait(STEP_MS / 2, run);
    }).then(function () {
      $('[data-confidence]').textContent = d.confidence + '% confident';
      addLog('Read as ' + d.fields[0][1].toLowerCase() + ', ' + d.confidence + '% confident');
      setStep('read', 'done');
      setStep('check', 'active');
      $('[data-reason]').textContent = d.reason;
      approveBtn.hidden = false;
      setStatus('Needs approval', 'wait');
      addLog('Paused for a person to check');
    }).catch(function () {});
  }

  function approve() {
    var d = SAMPLES[state.key], run = state.run;
    approveBtn.hidden = true;
    setStep('check', 'done');
    addLog('Approved by a person');
    setStep('deliver', 'active');
    setStatus('Delivering', 'run');
    wait(STEP_MS, run).then(function () {
      $$('[data-dest]').forEach(function (el) { if (el.getAttribute('data-dest') === d.dest) el.setAttribute('data-lit', ''); });
      setStep('deliver', 'done');
      addLog(d.done);
      setStatus('Done', 'done');
      state.busy = false;
      runBtn.disabled = false;
      runBtn.querySelector('.label').textContent = 'Run it again';
    }).catch(function () {});
  }

  $$('input[name="flow-sample"]').forEach(function (r) {
    r.addEventListener('change', function () { state.key = r.value; reset(); });
  });
  runBtn.addEventListener('click', function () {
    if (runBtn.querySelector('.label').textContent === 'Run it again') reset();
    start();
  });
  approveBtn.addEventListener('click', approve);

  root.setAttribute('data-ready', '');
  reset();
})();
