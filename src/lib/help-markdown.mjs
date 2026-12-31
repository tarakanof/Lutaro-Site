/**
 * What the help pages can write beyond plain Markdown:
 *
 * - a ```menu block: one camera menu path per line, "MENU →" is added. Text
 *   before " | " says which cameras the path is for.
 * - a quote that starts with [!NOTE], [!TIP] or [!WARNING] becomes a box.
 * - links that start with "/" get the site's base path.
 *
 * It also prepares two things for the design, without touching the words: the
 * number in front of a heading gets its own element, and table cells know the
 * name of their column, so that a phone can show each row as a small list.
 */
const escape = (text) => text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

/** One path as the camera's menu: every press is an element, the arrows stay in the text. */
export function menuHtml(source) {
  const lines = source.split('\n').map((line) => line.trim()).filter(Boolean);
  return lines
    .map((line) => {
      const [left, right] = line.includes(' | ') ? line.split(' | ') : ['', line];
      const [path, value] = right.split(' = ');
      const label = left ? `<span class="path-for">${escape(left)}</span> ` : '';
      const set = value ? ` <span class="path-set">= <strong>${escape(value)}</strong></span>` : '';
      const steps = path.split(' → ').map((step, i, all) =>
        ` <span class="path-step"><span class="path-arrow">→</span> ${escape(step)}${i === all.length - 1 ? set : ''}</span>`);
      return `<span class="path">${label}<span class="path-way"><span class="path-key">MENU</span>${steps.join('')}</span></span>`;
    })
    .join('\n');
}

const BOX = /^\[!(NOTE|TIP|WARNING)\]\s*/;
const NUMBER = /^\d+\.(?= )/;
const words = (node) => node.value ?? (node.children ?? []).map(words).join('');

function number(heading) {
  const first = heading.children[0];
  const found = first?.type === 'text' && first.value.match(NUMBER)?.[0];
  if (!found) return;
  first.value = first.value.slice(found.length);
  heading.children.unshift({ type: 'emphasis', data: { hName: 'span', hProperties: { className: ['number'] } }, children: [{ type: 'text', value: found }] });
}

/** Three columns or more do not fit on a phone, unless all but the first are only a few letters wide. */
function table(node) {
  const [head, ...rows] = node.children;
  const names = head.children.map(words);
  const longest = names.map((_, i) => Math.max(...rows.map((row) => words(row.children[i] ?? {}).length)));
  const narrow = names.length < 3 || longest.slice(1).reduce((sum, length) => sum + length, 0) <= 28;
  node.data = { hProperties: { role: 'table', className: [narrow ? 'narrow-table' : 'wide-table'] } };
  node.children.forEach((row) => {
    row.data = { hProperties: { role: 'row' } };
    row.children.forEach((cell, i) => {
      cell.data = { hProperties: row === head ? { role: 'columnheader' } : { role: 'cell', ...(names[i] && i > 0 && { dataLabel: names[i] }) } };
    });
  });
}

export function remarkHelp({ base = '' } = {}) {
  const walk = (node) => {
    if (node.type === 'code' && node.lang === 'menu') {
      node.type = 'html';
      node.value = menuHtml(node.value);
      return;
    }
    if (node.type === 'link' && node.url.startsWith('/')) node.url = base + node.url;
    if (node.type === 'heading') number(node);
    if (node.type === 'table') table(node);
    if (node.type === 'blockquote') {
      const first = node.children[0]?.children?.[0];
      const kind = first?.type === 'text' && first.value.match(BOX)?.[1];
      if (kind) {
        first.value = first.value.replace(BOX, '');
        node.data = { hName: 'aside', hProperties: { className: ['note', `note-${kind.toLowerCase()}`] } };
      }
    }
    node.children?.forEach(walk);
  };
  return walk;
}
