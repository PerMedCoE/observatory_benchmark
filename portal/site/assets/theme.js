/* Colour theme: "auto" follows the system; the choice is kept in this browser only.
   A URL hash "#theme=dark" or "#theme=light" overrides it (used for screenshots). */
(function () {
  var KEY = "cbm-portal-theme";
  function stored() { try { return localStorage.getItem(KEY) || "auto"; } catch (e) { return "auto"; } }
  function apply(mode) {
    var m = /theme=(dark|light)/.exec(location.hash);
    if (m) mode = m[1];
    var dark = mode === "dark" || (mode === "auto" && window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches);
    document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
    document.documentElement.setAttribute("data-theme-mode", mode);
  }
  apply(stored());
  window.cbmTheme = {
    cycle: function () {
      var order = ["auto", "light", "dark"], cur = stored();
      var next = order[(order.indexOf(cur) + 1) % order.length];
      try { localStorage.setItem(KEY, next); } catch (e) {}
      apply(next);
      return next;
    },
    mode: stored, apply: apply
  };
  if (window.matchMedia) {
    var mq = matchMedia("(prefers-color-scheme: dark)");
    var f = function () { apply(stored()); document.dispatchEvent(new Event("cbm-theme")); };
    if (mq.addEventListener) mq.addEventListener("change", f);
  }
  document.addEventListener("DOMContentLoaded", function () {
    var b = document.getElementById("theme-toggle");
    if (!b) return;
    var label = function () { b.textContent = "Theme: " + stored(); };
    label();
    b.addEventListener("click", function () { cbmTheme.cycle(); label(); document.dispatchEvent(new Event("cbm-theme")); });
  });
})();
