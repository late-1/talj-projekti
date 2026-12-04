// The add tags button of the list opens a box below the buttons of the
// selected references (select all, add tags, create .bib and delete). The box
// is as wide as the four buttons and a little below them, on top of the page,
// so a box of many rows covers the references below it without moving them.
// The tags are written in the box as on the add page (tag_editor.js), and
// save adds them to the selected references. The field of a new tag is open
// and ready for writing when the box opens.
// The button and Esc close the box; a click outside it does not. The box is
// closed when no reference is selected anymore.
(function () {
  const button = document.getElementById("add-tags");
  const box = document.getElementById("add-tags-box");
  const form = document.querySelector(".search-form");
  if (!button || !box || !form) {
    return;
  }
  const buttons = ["select-all", "add-tags", "create-bib", "delete-selected"]
    .map(function (id) {
      return document.getElementById(id);
    });

  function place() {
    if (box.hidden) {
      return;
    }
    const area = form.getBoundingClientRect();
    const rects = buttons.map(function (element) {
      return element.getBoundingClientRect();
    });
    const left = Math.min.apply(null, rects.map(function (rect) { return rect.left; }));
    const right = Math.max.apply(null, rects.map(function (rect) { return rect.right; }));
    const bottom = Math.max.apply(null, rects.map(function (rect) { return rect.bottom; }));
    const margin = parseFloat(getComputedStyle(document.documentElement).fontSize) / 2;
    box.style.left = left - area.left + "px";
    box.style.width = right - left + "px";
    box.style.top = bottom - area.top + margin + "px";
  }

  function open() {
    box.hidden = false;
    button.setAttribute("aria-expanded", "true");
    place();
    // + of tag_editor.js opens the field and moves the focus to it
    const plus = document.getElementById("add-selected-tag");
    if (plus && !plus.hidden) {
      plus.click();
    } else if (plus) {
      // the field was left open when the box was closed
      document.getElementById("new-selected-tag").focus();
    }
  }

  function close() {
    if (!box.hidden) {
      box.hidden = true;
      button.setAttribute("aria-expanded", "false");
    }
  }

  button.addEventListener("click", function () {
    if (box.hidden) {
      open();
    } else {
      close();
    }
  });

  // Esc in the field of a new tag only closes the field (tag_editor.js)
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !box.hidden && !event.defaultPrevented) {
      close();
      button.focus();
    }
  });

  // select.js disables the button when nothing is selected
  document.addEventListener("change", function () {
    if (button.disabled) {
      close();
    }
  });

  window.addEventListener("resize", place);
})();
