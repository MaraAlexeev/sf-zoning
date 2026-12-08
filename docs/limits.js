// Each example remains readable with scripting disabled.
(() => {
  const byId = id => document.getElementById(id);
  const fmt = n => n.toLocaleString('en-US');
  function check(id, label, pass, failure) {
    const verdict = document.createElement('b');
    verdict.className = pass ? '' : 'miss';
    verdict.textContent = pass ? '✓ Fits' : '✕ ' + failure;
    byId(id).replaceChildren(label + ' ', verdict);
  }

  const lot = byId('lot');
  const buttons = document.querySelectorAll('[data-count]');
  let homes = 4;
  function showCount() {
    // Table 207.9, Tier 3. Half a home rounds up under §207(b)(1).
    const area = Number(lot.value);
    const minimum = Math.floor((50 * area + 21780) / 43560);
    const address = lot.selectedOptions[0].text.split(' · ')[0];
    byId('lot-size').textContent = address + ' · ' + fmt(area) + ' square feet';
    buttons.forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.count === homes)));
    document.querySelectorAll('#count-demo .houses i').forEach((el, i) =>
      el.classList.toggle('on', i < homes));
    check('transit', 'Transit minimum · ' + minimum, homes >= minimum, 'Too few');
    check('program', 'Program maximum · 4', homes <= 4, 'Too many');
    const errors = [];
    if (homes < minimum) errors.push((minimum - homes) + ' short of the transit minimum');
    if (homes > 4) errors.push((homes - 4) + ' over the program limit');
    byId('count-answer').textContent = errors.length
      ? homes + ' homes would be ' + errors.join(' and ') + '.'
      : 'Four works here. It meets both counts exactly. Other rules still apply.';
  }
  buttons.forEach(b => b.addEventListener('click', () => {
    homes = +b.dataset.count;
    showCount();
  }));
  lot.addEventListener('change', showCount);

  const slider = byId('area');
  function showSize() {
    const size = Number(slider.value);
    byId('area-number').textContent = fmt(size);
    slider.setAttribute('aria-valuetext', fmt(size) + ' square feet');
    check('minimum', 'Replacement minimum · 3,600', size >= 3600, 'Too small');
    check('maximum', 'Neighborhood maximum · 3,000', size <= 3000, 'Too big');
    const errors = [];
    if (size < 3600) errors.push(fmt(3600 - size) + ' too small');
    if (size > 3000) errors.push(fmt(size - 3000) + ' too big');
    byId('size-answer').textContent = 'At ' + fmt(size) +
      ' square feet, the apartment is ' + errors.join(' and ') + '.';
  }
  slider.addEventListener('input', showSize);
  showCount();
  showSize();
  document.querySelectorAll('[data-controls]').forEach(el => { el.hidden = false; });
})();
