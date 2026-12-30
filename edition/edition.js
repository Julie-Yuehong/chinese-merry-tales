// The behaviour of the pages in edition/. Copied there by scripts/build_edition.py.

// Linked passages: every marked passage carries the number of its group
// (data-group). Pointing at one passage, or moving to it with the keyboard,
// lights up every passage of the same group in the three columns.
document.querySelectorAll('.passage[data-group]').forEach(passage => {
  passage.tabIndex = 0;
  const group = document.querySelectorAll(`.passage[data-group="${passage.dataset.group}"]`);
  const light = on => group.forEach(el => el.classList.toggle('lit', on));
  passage.addEventListener('mouseenter', () => light(true));
  passage.addEventListener('mouseleave', () => light(false));
  passage.addEventListener('focus', () => light(true));
  passage.addEventListener('blur', () => light(false));
});
