// Night and day. The sky above the tree is the switch (in windows too narrow
// for the tree, a small moon/sun button at the end of the menu): click it and the moon
// sets, the sun rises and the colours change (and the other way round).
// Night is the default; the choice is remembered in the browser.
document.addEventListener("click", function (event) {
  if (!event.target.closest(".sky, .theme-toggle")) return;
  var root = document.documentElement;
  var theme = root.dataset.theme === "light" ? "dark" : "light";
  root.classList.add("theme-fade");            // fade the colours instead of snapping
  root.dataset.theme = theme;
  var meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.content = theme === "light" ? "#fcfcfa" : "#101214";
  try { localStorage.setItem("theme", theme); } catch (e) {}
  clearTimeout(window.themeFade);
  window.themeFade = setTimeout(function () { root.classList.remove("theme-fade"); }, 1700);
});
