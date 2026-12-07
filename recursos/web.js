// SPDX-License-Identifier: AGPL-3.0-or-later
// Tema claro u oscuro y botones de copiar. No envía nada; solo guarda el tema elegido.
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
    var rotulo = boton.querySelector("span");
    rotulo.setAttribute("aria-live", "polite");
    boton.addEventListener("click", function () {
      copiar(document.getElementById(boton.dataset.copiar).textContent).then(function () {
        boton.classList.add("copiado"); rotulo.textContent = "Copiado";
      }, function () { rotulo.textContent = "No se ha podido copiar"; }).then(function () {
        setTimeout(function () { boton.classList.remove("copiado"); rotulo.textContent = "Copiar"; }, 2500);
      });
    });
  });

  // Un enlace directo a una pieza la abre.
  function abrir() {
    var d = location.hash && document.getElementById(location.hash.slice(1));
    if (d && d.tagName === "DETAILS") { d.open = true; }
  }
  addEventListener("hashchange", abrir); abrir();
})();
