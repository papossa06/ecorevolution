document.addEventListener('DOMContentLoaded', () => {
    const sidebar = document.querySelector('.sidebar');
    const iframe = document.getElementById('contentFrame');
    const buttons = sidebar.querySelectorAll('button[data-page]');
    const loader = document.getElementById('loader');
    const menuToggle = document.getElementById('menuToggle');
  
    // Mostrar loader mientras carga iframe
    iframe.addEventListener('load', () => {
      loader.classList.add('hidden');
    });
  
    function loadPage(page, openNewTab = false) {
      if (openNewTab) {
        window.open(page, '_blank', 'noopener');
      } else {
        loader.classList.remove('hidden');
        iframe.src = page;
      }
      if (window.innerWidth <= 768) {
        // Cerrar sidebar en móvil al seleccionar
        sidebar.classList.remove('open');
      }
    }
  
    buttons.forEach(btn => {
      btn.addEventListener('click', () => {
        const page = btn.getAttribute('data-page');
        const openNewTab = btn.hasAttribute('data-newtab');
        loadPage(page, openNewTab);
      });
    });
  
    // Toggle menú en móvil
    menuToggle.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });
  
    // Opcional: cerrar sidebar clic fuera en móvil
    document.addEventListener('click', (e) => {
      if (window.innerWidth <= 768 &&
          !sidebar.contains(e.target) &&
          e.target !== menuToggle) {
        sidebar.classList.remove('open');
      }
    });
  });
  