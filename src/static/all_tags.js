// The all tags button of the list. Esc closes the box; a click outside does
// not. Without JavaScript the box still opens and closes from the button.
//
// The box ends a little before select all, so that it is never on top of the
// buttons of the selected references or of the add tags box below them. When
// there is not enough room on the left of select all (a narrow screen), the
// box is as wide as the form and on top of the buttons below it. Then, when
// its lower side would cut a button so that the edge of the button shows
// below the box, the box is made tall enough to cover the button.
//
// The field at the top of the box filters the tags: a tag is shown when its
// name contains the text. × empties the field and shows every tag again.
(function () {
  const menu = document.getElementById("all-tags");
  if (!menu) {
    return;
  }
  const summary = menu.querySelector("summary");
  const box = document.getElementById("all-tags-box");
  const form = document.querySelector(".search-form");
  const selectAll = document.getElementById("select-all");
  const buttons = Array.from(document.querySelectorAll(
    ".search-form .selection-actions .button, .search-form #delete-selected"
  ));
  const filterRow = box.querySelector(".tag-filter");
  const filter = document.getElementById("tag-filter");
  const clear = document.getElementById("clear-tag-filter");
  const none = document.getElementById("no-matching-tags");
  const tags = Array.from(box.querySelectorAll(".tag"));

  // the narrowest box that is placed on the left of select all
  const MIN_WIDTH_REM = 12;

  function rem() {
    return parseFloat(getComputedStyle(document.documentElement).fontSize);
  }

  // placed also while the box is closed, so that it does not show for a moment
  // over the whole form before the toggle event
  function place() {
    box.style.right = "";
    if (!selectAll) {
      return;
    }
    const area = form.getBoundingClientRect();
    const end = selectAll.getBoundingClientRect().left - rem();
    if (end - area.left >= MIN_WIDTH_REM * rem()) {
      box.style.right = area.right - end + "px";
    }
  }

  function fit() {
    box.style.minHeight = "";
    if (!menu.open) {
      return;
    }
    // a taller box can cut the next row of buttons, so the rows are covered one by one
    let cut = true;
    while (cut) {
      cut = false;
      const rect = box.getBoundingClientRect();
      buttons.forEach(function (button) {
        const other = button.getBoundingClientRect();
        const under = other.height > 0 && other.left < rect.right && rect.left < other.right;
        if (!cut && under && other.top < rect.bottom && rect.bottom < other.bottom) {
          box.style.minHeight = other.bottom - rect.top + "px";
          cut = true;
        }
      });
    }
  }

  function filterTags() {
    const text = filter.value.trim().toLowerCase();
    let shown = 0;
    tags.forEach(function (tag) {
      tag.hidden = !tag.textContent.toLowerCase().includes(text);
      if (!tag.hidden) {
        shown += 1;
      }
    });
    none.hidden = shown > 0;
    clear.hidden = filter.value === "";
    fit();
  }

  if (filterRow) {
    filterRow.hidden = false;
    filter.addEventListener("input", filterTags);
    // Enter in the field would send the search form
    filter.addEventListener("keydown", function (event) {
      if (event.key === "Enter") {
        event.preventDefault();
      }
    });
    clear.addEventListener("click", function () {
      filter.value = "";
      filterTags();
      filter.focus();
    });
  }

  // again before opening, in case the buttons have moved (fonts, theme)
  place();
  summary.addEventListener("click", place);
  menu.addEventListener("toggle", function () {
    place();
    fit();
    if (menu.open && filterRow) {
      filter.focus();
    }
  });
  window.addEventListener("resize", function () {
    place();
    fit();
  });

  menu.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && menu.open) {
      event.preventDefault();
      menu.open = false;
      summary.focus();
    }
  });
})();
