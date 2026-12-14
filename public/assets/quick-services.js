(() => {
  'use strict';

  const dialog = document.querySelector('.quick-dialog');
  const lineId = window.SITE_CONFIG.line.split('/').pop();
  const mobile = /Android|iPhone|iPad|iPod/.test(navigator.userAgent)
    || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);

  const lineUrl = link => {
    const message = encodeURIComponent(link.dataset.message);
    return `https://line.me/R/oaMessage/${encodeURIComponent(lineId)}/?${message}`;
  };

  const jobs = window.ESTIMATE_CONFIG.smallJobs;
  const panel = document.querySelector('#job-estimate');
  const modes = document.querySelector('.estimate-modes');
  const options = panel.querySelector('#job-options');
  const select = panel.querySelector('#job-select');
  const result = panel.querySelector('.job-result');
  const contact = result.querySelector('.quick-line');
  const money = n => n.toLocaleString('th-TH');

  for (const [key, job] of Object.entries(jobs)) {
    const label = document.createElement('label');
    const radio = document.createElement('input');
    radio.type = 'radio';
    radio.name = 'small-job';
    radio.value = key;
    const price = document.createElement('b');
    price.textContent = money(job.price) + ' บาท';
    label.append(radio, job.name, price);
    options.append(label);
    select.add(new Option(job.name + ' · ฿' + money(job.price), key));
  }

  function choose(key) {
    const job = jobs[key];
    select.value = key;
    options.querySelectorAll('input')[select.selectedIndex].checked = true;
    result.querySelector('h3').textContent = job.name;
    result.querySelector('strong').textContent = money(job.price);
    result.querySelector('.job-time').textContent = 'ประมาณ ' + job.days + ' วันทำการ';
    result.querySelector('.job-scope').textContent = job.scope;
    contact.dataset.message = job.message;
    if (mobile) contact.href = lineUrl(contact);
  }

  function syncMode() {
    const small = location.hash === '#small-jobs';
    panel.hidden = !small;
    document.querySelector('.estimate-stepper').hidden = small;
    document.querySelector('#project-estimator-form').hidden = small;
    for (const link of modes.querySelectorAll('a')) {
      if ((link.hash === '#small-jobs') === small) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    }
    const key = new URL(location.href).searchParams.get('job');
    if (small && Object.hasOwn(jobs, key)) choose(key);
  }

  panel.addEventListener('change', event => {
    const key = event.target.value;
    choose(key);
    const url = new URL(location.href);
    url.searchParams.set('job', key);
    history.replaceState(history.state, '', url);
  });
  choose(select.value);
  modes.hidden = false;
  syncMode();
  window.addEventListener('hashchange', () => {
    if (['#small-jobs', '#estimator-form'].includes(location.hash)) syncMode();
  });
  window.addEventListener('buzlike:home-intent', syncMode);
  if (location.hash === '#small-jobs') {
    document.fonts.ready.then(() => {
      if (location.hash === '#small-jobs') document.querySelector('#small-jobs').scrollIntoView({behavior:'instant'});
    });
  }

  for (const link of document.querySelectorAll('.quick-line, [data-pilot-line]')) {
    if (mobile) {
      link.href = lineUrl(link);
      link.removeAttribute('target');
      continue;
    }

    // Desktop browsers use the official profile link if a QR dialog is unavailable.
    if (!dialog?.showModal || !window.qrcode) continue;
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const qr = window.qrcode(0, 'M');
      qr.addData(lineUrl(link));
      qr.make();
      const image = dialog.querySelector('img');
      const size = 3 * (qr.getModuleCount() + 8);
      image.width = image.height = size;
      image.src = qr.createDataURL(3, 12);
      dialog.querySelector('h3').textContent = link.dataset.pilotLine || link.closest('article').querySelector('h3').textContent;
      dialog.showModal();
      event.preventDefault();
    });
  }
})();
