(() => {
  const links = Array.from(document.querySelectorAll('a.zoom'));
  if (!links.length || typeof HTMLDialogElement === 'undefined') return;

  const viewer = document.createElement('dialog');
  viewer.className = 'viewer';
  viewer.setAttribute('aria-label', 'Photograph viewer');
  viewer.innerHTML = `<button type="button" class="dismiss" data-close autofocus aria-label="Close photograph viewer">Close ×</button>
    <img alt=""><div class="viewer-bar"><button type="button" data-prev aria-label="Previous photograph">←</button>
    <span aria-live="polite"></span><button type="button" data-next aria-label="Next photograph">→</button></div>`;
  document.body.append(viewer);
  const image = viewer.querySelector('img');
  const label = viewer.querySelector('span');
  let index = 0;
  let opener;
  function show(position) {
    index = (position + links.length) % links.length;
    const link = links[index];
    image.alt = link.querySelector('img').alt;
    image.src = link.href;
    label.textContent = link.parentElement.querySelector('figcaption').textContent;
  }
  links.forEach((link, position) => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    opener = link;
    show(position);
    viewer.showModal();
    document.documentElement.classList.add('viewing');
  }));
  viewer.querySelector('[data-close]').onclick = () => viewer.close();
  viewer.querySelector('[data-prev]').onclick = () => show(index - 1);
  viewer.querySelector('[data-next]').onclick = () => show(index + 1);
  for (const button of viewer.querySelectorAll('[data-prev],[data-next]')) button.hidden = links.length === 1;
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(index + (event.key === 'ArrowLeft' ? -1 : 1));
    }
  });
  viewer.addEventListener('close', () => {
    document.documentElement.classList.remove('viewing');
    opener?.focus({preventScroll:true});
  });
})();
