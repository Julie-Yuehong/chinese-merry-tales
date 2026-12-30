// The behaviour of the pages in edition/. Copied there by scripts/build_edition.py.

const passages = document.querySelectorAll('.passage[data-group]');
const columns = document.querySelectorAll('.version');
let pinned = [];   // the groups kept alight by a "reading" button

// Light up every passage of the given groups, and nothing else.
// A column that has passages of its own but none in these groups shows a
// dashed box: there is no marked counterpart in that version.
function show(groups) {
  passages.forEach(el => el.classList.toggle('lit', groups.includes(el.dataset.group)));
  columns.forEach(column => {
    const box = column.querySelector('.absent');
    if (box) box.hidden = groups.length === 0 || column.querySelector('.passage.lit') !== null;
  });
}

// 1. Linked passages: pointing at a passage, or moving to it with the
//    keyboard, lights up its whole group in the three columns.
passages.forEach(passage => {
  passage.tabIndex = 0;
  const on = () => show([passage.dataset.group]);
  const off = () => show(pinned);
  passage.addEventListener('mouseenter', on);
  passage.addEventListener('mouseleave', off);
  passage.addEventListener('focus', on);
  passage.addEventListener('blur', off);
});

// 2. Two readings of the same characters: a button keeps its passages
//    alight until it is pressed again or the other button is pressed.
const readings = document.querySelectorAll('.reading');
readings.forEach(button => {
  button.addEventListener('click', () => {
    const wasOn = button.getAttribute('aria-pressed') === 'true';
    readings.forEach(other => other.setAttribute('aria-pressed', 'false'));
    pinned = wasOn ? [] : button.dataset.groups.split(' ');
    if (!wasOn) button.setAttribute('aria-pressed', 'true');
    show(pinned);
  });
});

// 3. The menu: mark the page we are on.
document.querySelectorAll('.menu a').forEach(link => {
  if (link.getAttribute('href') === location.pathname.split('/').pop()) link.setAttribute('aria-current', 'page');
});
