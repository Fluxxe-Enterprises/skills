/* SPDX-License-Identifier: MIT
 * Copyright (c) 2026 Fluxxe Enterprises LLC
 */
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const normalizeHex = value => {
    const digits = value.trim().replace(/^#/, '');
    if (/^[0-9a-f]{3}$/i.test(digits)) return '#' + [...digits].map(digit => digit + digit).join('').toUpperCase();
    if (/^[0-9a-f]{6}$/i.test(digits)) return '#' + digits.toUpperCase();
    return null;
  };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const luminance = h => rgb(h).map(c => {
    const s = c / 255;
    return s <= .04045 ? s / 12.92 : ((s + .055) / 1.055) ** 2.4;
  }).reduce((n, c, i) => n + c * [.2126, .7152, .0722][i], 0);
  const contrast = (a, b) => {
    const ls = [luminance(a), luminance(b)].sort((x, y) => x - y);
    return (ls[1] + .05) / (ls[0] + .05);
  };
  const theme = byId('theme');
  if (theme) theme.addEventListener('change', () => {
    document.documentElement.dataset.theme = theme.value;
    document.querySelector('meta[name="color-scheme"]').content = theme.value;
    const preset = byId('contrast-pair');
    const index = [...preset.options].findIndex(option => option.dataset.theme === theme.value &&
      option.hasAttribute('data-theme-default'));
    if (index > 0 && preset.selectedIndex > 0) {
      preset.selectedIndex = index;
      applyPair();
    }
  });
  const print = byId('print-guide');
  if (print) print.addEventListener('click', () => window.print());
  for (const button of document.querySelectorAll('.copy')) button.addEventListener('click', async () => {
    const details = button.closest('details');
    const source = details.querySelector('code').textContent;
    const status = details.querySelector('.copy-status');
    try {
      if (!navigator.clipboard || !window.isSecureContext) throw new Error('manual');
      await navigator.clipboard.writeText(source);
      status.textContent = 'Copied to clipboard.';
    } catch (_) {
      let area = details.querySelector('textarea.manual-copy');
      if (!area) {
        area = document.createElement('textarea');
        area.className = 'manual-copy';
        area.setAttribute('aria-label', 'Selected code for manual copying');
        area.readOnly = true;
        details.append(area);
      }
      area.value = source;
      area.focus();
      area.select();
      status.textContent = 'Code selected. Press Command+C on Mac or Ctrl+C on Windows to copy.';
    }
  });
  function updateContrast() {
    const a = normalizeHex(byId('fg').value), b = normalizeHex(byId('bg').value);
    for (const [id, val] of [['fg', a], ['bg', b]]) {
      const ok = Boolean(val);
      byId(id).setAttribute('aria-invalid', String(!ok));
      byId(id + '-chip').style.backgroundColor = ok ? val : 'transparent';
    }
    if (!a || !b) {
      byId('contrast-result').textContent = 'Enter an opaque HEX color for each field, such as #253047 or #FFF.';
      byId('contrast-preview').style.removeProperty('color');
      byId('contrast-preview').style.removeProperty('background-color');
      return;
    }
    const ratio = contrast(a, b);
    byId('contrast-result').textContent = `${ratio.toFixed(4)}:1 · Normal text AA: ${ratio >= 4.5 ? 'Pass' : 'Fail'} · Large text AA: ${ratio >= 3 ? 'Pass' : 'Fail'} · Meaningful UI cue contrast: ${ratio >= 3 ? 'Pass' : 'Fail'}. Unrounded ratio determines results.`;
    byId('contrast-preview').style.color = a;
    byId('contrast-preview').style.backgroundColor = b;
  }
  function updateConverter() {
    const value = normalizeHex(byId('convert').value);
    const ok = Boolean(value);
    byId('convert').setAttribute('aria-invalid', String(!ok));
    byId('convert-chip').style.backgroundColor = ok ? value : 'transparent';
    if (!ok) { byId('convert-result').textContent = 'Enter an opaque three- or six-digit HEX color.'; return; }
    const channels = rgb(value), [r, g, b] = channels.map(c => c / 255);
    const hi = Math.max(r, g, b), lo = Math.min(r, g, b), delta = hi - lo;
    const l = (hi + lo) / 2;
    let h = 0, s = 0;
    if (delta) {
      s = delta / (1 - Math.abs(2 * l - 1));
      h = (hi === r ? ((g - b) / delta) % 6 : hi === g ? (b - r) / delta + 2 : (r - g) / delta + 4) * 60;
      if (h < 0) h += 360;
    }
    const k = 1 - hi;
    const cmyk = k === 1 ? [0, 0, 0, 100] : [r, g, b].map(c => (1 - c - k) / (1 - k) * 100).concat(k * 100);
    byId('convert-result').textContent = `${value.toUpperCase()} · RGB ${channels.join(', ')} · HSL ${h.toFixed(2)}°, ${(s * 100).toFixed(2)}%, ${(l * 100).toFixed(2)}% · Approx. C, M, Y, K ${cmyk.map(c => c.toFixed(2) + '%').join(', ')}`;
  }
  function updateReverseConverter() {
    const values = [...'cmyk'].map(channel => {
      const field = byId('cmyk-' + channel);
      const value = field.valueAsNumber;
      const ok = Number.isFinite(value) && value >= 0 && value <= 100;
      field.setAttribute('aria-invalid', String(!ok));
      return ok ? value / 100 : null;
    });
    const swatch = byId('reverse-chip');
    const result = byId('reverse-result');
    if (values.includes(null)) {
      swatch.style.backgroundColor = 'transparent';
      result.textContent = 'Enter a percentage from 0 to 100 in each field.';
      return;
    }
    const [c, m, y, k] = values;
    const channels = [c, m, y].map(ink => Math.round(255 * (1 - ink) * (1 - k)));
    const hex = '#' + channels.map(value => value.toString(16).padStart(2, '0')).join('').toUpperCase();
    swatch.style.backgroundColor = hex;
    result.textContent = `${hex} · RGB ${channels.join(', ')} · approximate sRGB preview`;
  }

  function applyPair() {
    const pair = byId('contrast-pair').value;
    if (!pair) return;
    const [foreground, background] = pair.split(',');
    byId('fg').value = foreground;
    byId('bg').value = background;
    updateContrast();
  }

  const rowText = item => [...item.cells].map(cell => cell.textContent).join(' ').toLowerCase();
  function setupFilter({selector, search, filter, count, singular, matches}) {
    const items = [...document.querySelectorAll(selector)];
    const input = byId(search);
    const secondary = filter ? byId(filter) : null;
    function update() {
      const term = input.value.trim().toLowerCase();
      let visible = 0;
      for (const item of items) {
        const show = matches(item, term, secondary);
        item.hidden = !show;
        if (show) visible++;
      }
      byId(count).textContent = `${visible} of ${items.length} ${singular}`;
    }
    input.addEventListener('input', update);
    if (secondary) secondary.addEventListener('change', update);
    update();
  }

  const pair = byId('contrast-pair');
  pair.addEventListener('change', applyPair);
  pair.selectedIndex = [...pair.options].findIndex(option =>
    option.dataset.theme === 'light' && option.hasAttribute('data-theme-default'));
  byId('swap-colors').addEventListener('click', () => {
    const foreground = byId('fg');
    const background = byId('bg');
    [foreground.value, background.value] = [background.value, foreground.value];
    pair.selectedIndex = 0;
    updateContrast();
  });
  for (const id of ['fg', 'bg']) byId(id).addEventListener('input', () => {
    pair.selectedIndex = 0;
    updateContrast();
  });
  byId('convert').addEventListener('input', updateConverter);
  for (const channel of 'cmyk') byId('cmyk-' + channel).addEventListener('input', updateReverseConverter);
  setupFilter({
    selector: '.recipe', search: 'recipe-search', count: 'recipe-count', singular: 'recipes',
    matches: (item, term) => [...item.querySelectorAll(':scope > h3, :scope > p')]
      .some(node => node.textContent.toLowerCase().includes(term))
  });
  setupFilter({
    selector: '#audit-table tbody tr', search: 'audit-search', filter: 'audit-fails',
    count: 'audit-count', singular: 'pairings',
    matches: (item, term, filter) => rowText(item).includes(term) &&
      (!filter.checked || item.dataset.failed === 'true')
  });
  setupFilter({
    selector: '#production-colors tbody tr', search: 'color-search', filter: 'color-group',
    count: 'color-count', singular: 'colors',
    matches: (item, term, filter) => rowText(item).includes(term) &&
      (!filter.value || item.dataset.group === filter.value)
  });
  updateContrast();
  updateConverter();
  updateReverseConverter();
})();
