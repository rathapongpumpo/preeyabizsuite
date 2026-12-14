(() => {
  'use strict';
  const card = document.getElementById('buzlike-cmms');
  if (!card || card.dataset.initialized) return;
  card.dataset.initialized = 'true';

  const find = selector => card.querySelector(selector);
  const history = find('.cmms-history');
  const next = find('.cmms-next');
  const ticket = find('.cmms-ticket');
  const nodes = [...find('.cmms-flow').children];
  const stages = [
    { status: 'รอรับงาน', action: 'มอบหมายให้ช่างนัท', parts: 'ยังไม่เบิก', state: 'waiting' },
    { status: 'มอบหมายแล้ว · 09:05', action: 'เริ่มซ่อมและเบิกสายพาน 1 เส้น', parts: 'ยังไม่เบิก', state: 'working' },
    { status: 'กำลังซ่อม · 09:15', action: 'ปิดงานซ่อม', parts: 'เบิก 1 เส้น', state: 'working' },
    { status: 'ปิดงานแล้ว · 09:45', action: 'ดูประวัติเครื่อง', parts: 'ใช้ 1 เส้น', state: 'closed' }
  ];
  let step = 0;
  let lastPress = -Infinity;

  function render() {
    const {status, action, parts, state} = stages[step];
    const closed = state === 'closed';
    const remaining = step < 2 ? 4 : 3;
    ticket.dataset.state = state;
    find('[data-step]').textContent = step + 1;
    find('[data-status]').textContent = status;
    find('[data-owner]').textContent = step ? 'ช่างนัท' : 'ยังไม่มอบหมาย';
    find('[data-parts]').textContent = parts + ' · ' + (step ? 'เหลือ ' : 'สายพานสำรอง ') + remaining + ' เส้น';
    find('[data-repair]').hidden = !closed;
    find('.cmms-elapsed').hidden = !closed;
    nodes.forEach((node, index) => {
      node.classList.toggle('done', closed || index < step);
      if (index === step) node.setAttribute('aria-current', 'step');
      else node.removeAttribute('aria-current');
    });
    next.textContent = action;
  }

  next.addEventListener('keydown', event => {
    if (event.repeat && (event.key === 'Enter' || event.key === ' ')) event.preventDefault();
  });
  next.addEventListener('click', () => {
    const now = performance.now();
    if (now - lastPress < 350) return;
    lastPress = now;
    if (step === stages.length - 1) {
      history.open = true;
      history.querySelector('summary').focus({preventScroll:true});
      history.scrollIntoView({block:'nearest', behavior:'instant'});
      return;
    }
    step++;
    render();
    next.focus({preventScroll:true});
  });
  find('.cmms-reset').addEventListener('click', () => {
    step = 0;
    lastPress = -Infinity;
    history.open = false;
    render();
    next.focus();
  });
  find('#cmms-invite').textContent = 'ลองปิดใบงานซ่อมเครื่องบรรจุ 02';
  find('.cmms-controls').hidden = false;

  // Only compensate for headers that actually overlay the top of the viewport.
  function updateOffset() {
    let edge = 0;
    for (const element of document.elementsFromPoint(innerWidth / 2, 1)) {
      if (['fixed','sticky'].includes(getComputedStyle(element).position)) {
        edge = Math.max(edge, element.getBoundingClientRect().bottom);
      }
    }
    card.style.setProperty('--cmms-offset', Math.ceil(edge + 24) + 'px');
  }
  document.querySelector('.cmms-jump')?.addEventListener('click', updateOffset);
  if (location.hash === '#buzlike-cmms') {
    const anchor = new AbortController();
    const cancel = () => anchor.abort();
    for (const type of ['wheel','touchstart','pointerdown','keydown']) {
      window.addEventListener(type, cancel, {once:true, passive:true, signal:anchor.signal});
    }
    // Browsers may restore the previous scroll position after a reload.
    const loaded = new Promise(resolve => window.addEventListener('pageshow', resolve, {once:true}));
    Promise.all([loaded, document.fonts.ready]).then(() => requestAnimationFrame(() => {
      if (anchor.signal.aborted) return;
      anchor.abort();
      if (location.hash !== '#buzlike-cmms') return;
      updateOffset();
      card.scrollIntoView({block:'start', behavior:'instant'});
    }));
  }
})();
