(function () {
  const key = "oro-dtr-theme";
  const root = document.documentElement;
  const toggle = document.getElementById("themeToggle");

  function applyTheme(theme, animate) {
    if (animate) {
      root.dataset.transitionTheme = theme;
      root.classList.remove("theme-wipe-active");
      void root.offsetWidth;
      root.classList.add("theme-wipe-active");

      window.setTimeout(() => {
        root.dataset.theme = theme;
        localStorage.setItem(key, theme);
        if (toggle) {
          toggle.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
        }
      }, 120);

      window.setTimeout(() => {
        root.classList.remove("theme-wipe-active");
        delete root.dataset.transitionTheme;
      }, 860);

      return;
    }

    root.dataset.theme = theme;
    localStorage.setItem(key, theme);
    if (toggle) {
      toggle.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    }
  }

  const saved = localStorage.getItem(key);
  const preferred = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  applyTheme(saved || preferred, false);

  if (toggle) {
    toggle.addEventListener("click", function () {
      applyTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
    });
  }
})();
