// The theme menu of the top bar: clicking outside the menu or pressing Esc
// closes it. Without JavaScript the menu still works, it just stays open
// until it is clicked again.
(function () {
  const menu = document.getElementById("theme-menu");
  if (!menu) {
    return;
  }
  const summary = menu.querySelector("summary");

  document.addEventListener("click", function (event) {
    if (menu.open && !menu.contains(event.target)) {
      menu.open = false;
    }
  });

  menu.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && menu.open) {
      event.preventDefault();
      menu.open = false;
      summary.focus();
    }
  });
})();
