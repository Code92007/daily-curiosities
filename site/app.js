const search = document.querySelector('#search');
const filters = [...document.querySelectorAll('[data-filter]')];
const notes = [...document.querySelectorAll('.note')];
const emptyState = document.querySelector('.empty-state');
const searchStatus = document.querySelector('#search-status');
let selectedTag = '';

function filterNotes() {
  const words = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
  let count = 0;
  for (const note of notes) {
    const matchesTag = !selectedTag || JSON.parse(note.dataset.tags).includes(selectedTag);
    const matchesSearch = words.every(word => note.dataset.search.includes(word));
    note.hidden = !(matchesTag && matchesSearch);
    if (!note.hidden) count++;
  }
  emptyState.hidden = count > 0;
  searchStatus.textContent = `显示 ${count} 张便签，共 ${notes.length} 张。`;
  for (const button of filters) {
    const active = button.dataset.filter === selectedTag;
    button.classList.toggle('active', active);
    button.setAttribute('aria-pressed', String(active));
  }
}

search.addEventListener('input', filterNotes);
for (const button of filters) {
  button.addEventListener('click', () => {
    selectedTag = button.dataset.filter;
    filterNotes();
  });
}
document.querySelector('#reset-search').addEventListener('click', () => {
  selectedTag = '';
  search.value = '';
  filterNotes();
  search.focus();
});
filterNotes();
