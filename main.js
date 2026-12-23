const iframe = document.getElementById('contentFrame');
const enlaces = document.querySelectorAll('nav a');

// Marca en el menú la sección que se ve, también al usar el botón "atrás"
function marcarSeccion() {
  const pagina = iframe.contentWindow.location.pathname;
  enlaces.forEach((enlace) => {
    if (enlace.pathname === pagina) {
      enlace.setAttribute('aria-current', 'page');
    } else {
      enlace.removeAttribute('aria-current');
    }
  });
}

iframe.addEventListener('load', marcarSeccion);
