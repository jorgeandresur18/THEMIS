/* THEMIS Research: progressive enhancement of the private panel (058, ADR-0037).
   Served from the panel itself (CSP script-src 'self'); no inline code, no network request, no
   cookie and no identifier. Every page works without it. It only:
   - keeps the chosen light or dark theme and the collapsed menu in localStorage;
   - shows or hides the password and marks the sign-in button as busy while the form is sent;
   - copies the text of a code block (server commands) and opens the print dialog. */
(function () {
  "use strict";
  var root = document.documentElement;
  function stored(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }
  function store(key, value) {
    try { window.localStorage.setItem(key, value); } catch (e) { /* private mode */ }
  }
  var theme = stored("themis-theme");
  if (theme === "light" || theme === "dark") { root.setAttribute("data-theme", theme); }
  root.classList.add("js");

  function ready() {
    var i;
    var themeButtons = document.querySelectorAll("[data-action='theme']");
    for (i = 0; i < themeButtons.length; i++) {
      themeButtons[i].hidden = false;
      themeButtons[i].addEventListener("click", function () {
        var dark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
        var current = root.getAttribute("data-theme") || (dark ? "dark" : "light");
        var next = current === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        store("themis-theme", next);
      });
    }

    var collapse = document.getElementById("nav-collapsed");
    if (collapse) {
      if (stored("themis-nav") === "collapsed" && window.innerWidth > 960) { collapse.checked = true; }
      collapse.addEventListener("change", function () {
        if (window.innerWidth > 960) { store("themis-nav", collapse.checked ? "collapsed" : "open"); }
      });
    }

    var reveal = document.querySelector("[data-action='reveal']");
    var password = document.getElementById("password");
    if (reveal && password) {
      reveal.hidden = false;
      reveal.addEventListener("click", function () {
        var show = password.type === "password";
        password.type = show ? "text" : "password";
        reveal.setAttribute("aria-pressed", show ? "true" : "false");
        reveal.textContent = show ? "Ocultar" : "Mostrar";
        password.focus();
      });
    }

    var login = document.querySelector("form[data-form='login']");
    if (login) {
      login.addEventListener("submit", function (event) {
        var button = login.querySelector("button[type='submit']");
        if (login.getAttribute("aria-busy") === "true") { event.preventDefault(); return; }
        if (password) { password.type = "password"; }
        login.setAttribute("aria-busy", "true");
        if (button) { button.classList.add("busy"); button.setAttribute("aria-disabled", "true"); }
      });
    }

    var copies = document.querySelectorAll("[data-action='copy']");
    for (i = 0; i < copies.length; i++) {
      copies[i].hidden = false;
      copies[i].addEventListener("click", function (event) {
        var button = event.currentTarget;
        var target = document.getElementById(button.getAttribute("data-target"));
        if (!target || !navigator.clipboard) { return; }
        navigator.clipboard.writeText(target.textContent).then(function () {
          var label = button.textContent;
          button.textContent = "Copiado";
          window.setTimeout(function () { button.textContent = label; }, 1600);
        });
      });
    }

    var prints = document.querySelectorAll("[data-action='print']");
    for (i = 0; i < prints.length; i++) {
      prints[i].hidden = false;
      prints[i].addEventListener("click", function () { window.print(); });
    }
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", ready);
  } else {
    ready();
  }
})();
