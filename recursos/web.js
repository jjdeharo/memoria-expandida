// SPDX-License-Identifier: AGPL-3.0-or-later
// Tema, idioma y botones de copiar. No envía nada; solo guarda el tema y el idioma elegidos.
(function () {
  "use strict";
  var CLAVE = "memoria-expandida:tema", raiz = document.documentElement;
  var sistema = matchMedia("(prefers-color-scheme: dark)");
  function guardado() { try { return localStorage.getItem(CLAVE); } catch (e) { return null; } }
  document.querySelector(".tema").addEventListener("click", function () {
    var oscuro = raiz.dataset.theme !== "dark";
    raiz.dataset.theme = oscuro ? "dark" : "light";
    // Si coincide con el del dispositivo, se vuelve a seguir al dispositivo.
    try {
      if (oscuro === sistema.matches) { localStorage.removeItem(CLAVE); } else { localStorage.setItem(CLAVE, raiz.dataset.theme); }
    } catch (e) {}
  });
  sistema.addEventListener("change", function (ev) {
    if (!guardado()) { raiz.dataset.theme = ev.matches ? "dark" : "light"; }
  });

  function copiar(texto) {
    if (navigator.clipboard && isSecureContext) { return navigator.clipboard.writeText(texto); }
    var t = document.createElement("textarea");
    t.value = texto; t.style.position = "fixed"; t.style.opacity = "0";
    document.body.appendChild(t); t.select();
    var bien = document.execCommand("copy");
    t.remove();
    return bien ? Promise.resolve() : Promise.reject();
  }
  document.querySelectorAll("[data-copiar]").forEach(function (boton) {
    var rotulo = boton.querySelector("span"), inicial = rotulo.textContent;
    rotulo.setAttribute("aria-live", "polite");
    boton.addEventListener("click", function () {
      copiar(document.getElementById(boton.dataset.copiar).textContent).then(function () {
        boton.classList.add("copiado"); rotulo.textContent = boton.dataset.copiado;
      }, function () { rotulo.textContent = boton.dataset.error; }).then(function () {
        setTimeout(function () { boton.classList.remove("copiado"); rotulo.textContent = inicial; }, 2500);
      });
    });
  });

  // Idioma: se recuerda el elegido, y el menú se cierra al pulsar fuera o con Escape.
  var menu = document.querySelector(".idiomas");
  menu.addEventListener("click", function (ev) {
    var enlace = ev.target.closest("[data-idioma]");
    if (enlace) { try { localStorage.setItem("memoria-expandida:idioma", enlace.dataset.idioma); } catch (e) {} }
  });
  document.addEventListener("click", function (ev) { if (!menu.contains(ev.target)) { menu.open = false; } });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
  });

  // Un enlace directo a una pieza la abre.
  function abrir() {
    var d = location.hash && document.getElementById(location.hash.slice(1));
    if (d && d.tagName === "DETAILS") { d.open = true; }
  }
  addEventListener("hashchange", abrir); abrir();
})();
