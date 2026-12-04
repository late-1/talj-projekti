// The bibtex, cite, notes and tags buttons of the BibTeX page: each button opens its
// box and closes the others, and pressing the button of the open box closes
// it. At most one box is open at a time; by default all are closed.
// An address ending with the id of a box (#notes-box after saving the notes)
// opens that box.
(function () {
  const buttons = Array.from(document.querySelectorAll(".box-toggle"));

  buttons.forEach(function (button) {
    button.addEventListener("click", function () {
      const opening = button.getAttribute("aria-expanded") !== "true";
      buttons.forEach(function (other) {
        const open = other === button && opening;
        other.setAttribute("aria-expanded", open ? "true" : "false");
        document.getElementById(other.dataset.box).hidden = !open;
      });
    });
  });

  const opened = buttons.find(function (button) {
    return "#" + button.dataset.box === window.location.hash;
  });
  if (opened) {
    opened.click();
  }
})();
