// Task items (`- [ ]`) start with a box in the Typst export; MyST drops the brackets. From devnote-template typst-fallbacks.
function markTask(item) {
  const [first] = item.children || [];
  const [opening] = first?.type === 'paragraph' ? first.children || [] : [];
  const blankLineTask = opening?.type === 'text' && opening.value.startsWith(' ');
  if (typeof item.checked !== 'boolean' && !blankLineTask) return;
  const mark = { type: 'raw', typst: item.checked ? '☑ ' : '☐ ' };
  if (first?.type === 'paragraph') first.children = [mark, ...(first.children || [])];
  else item.children = [mark, ...(item.children || [])];
}
const walk = (n) => { if (n.type === 'listItem') markTask(n); (n.children || []).forEach(walk); };
export default { name: 'typst-tasks', transforms: [{ name: 'typst-tasks', stage: 'document', plugin: () => (tree) => walk(tree) }] };
