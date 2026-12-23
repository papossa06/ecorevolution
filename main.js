document.addEventListener('DOMContentLoaded', () => {
  const sidebar = document.querySelector('.sidebar');
  const iframe = document.getElementById('contentFrame');
  const loader = document.getElementById('loader');
  const menuToggle = document.getElementById('menuToggle');
  const fondo = document.getElementById('fondoMenu');

  // En móvil el menú se abre encima del contenido; el fondo lo cierra al tocarlo
  function mostrarMenu(abierto) {
    sidebar.classList.toggle('open', abierto);
    fondo.classList.toggle('open', abierto);
    menuToggle.setAttribute('aria-expanded', String(abierto));
  }

  iframe.addEventListener('load', () => loader.classList.add('hidden'));

  sidebar.querySelectorAll('button[data-page]').forEach((btn) => {
    btn.addEventListener('click', () => {
      loader.classList.remove('hidden');
      iframe.src = btn.dataset.page;
      mostrarMenu(false);
    });
  });

  menuToggle.addEventListener('click', () => mostrarMenu(!sidebar.classList.contains('open')));
  fondo.addEventListener('click', () => mostrarMenu(false));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') mostrarMenu(false);
  });
});
