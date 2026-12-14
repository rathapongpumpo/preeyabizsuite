(() => {
  'use strict';
  const bar = document.querySelector('.mobile-contact-bar');
  if (!bar) return;
  const menu = document.querySelector('.menu-button');
  const mobile = matchMedia('(max-width: 900px)');

  function update() {
    const editing = document.activeElement?.closest('textarea, select, [contenteditable="true"], input:not([type="checkbox"],[type="radio"],[type="button"],[type="submit"])');
    bar.hidden = !mobile.matches || bar.inert || !!editing ||
      menu?.getAttribute('aria-expanded') === 'true' || !!document.querySelector('dialog[open]');
  }

  // Scroll position does not control the bar. Only changes in interaction mode do.
  const observer = new MutationObserver(update);
  if (menu) observer.observe(menu, {attributes:true, attributeFilter:['aria-expanded']});
  observer.observe(bar, {attributes:true, attributeFilter:['inert']});
  for (const dialog of document.querySelectorAll('dialog')) {
    observer.observe(dialog, {attributes:true, attributeFilter:['open']});
  }
  mobile.addEventListener('change', update);
  document.addEventListener('focusin', update);
  document.addEventListener('focusout', () => requestAnimationFrame(update));
  update();
})();
