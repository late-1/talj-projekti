// The tags of a reference on the list are in one row on the right, ending
// next to the checkbox and on its level, which is the line of the lowest text
// of the box (the venue, or the type on a narrow screen; see main.css). The
// row starts where that text ends, and only the tags that fit whole are shown, the most used first;
// ... tells that there are more.
(function () {
  const GAP = 16;

  // the last line of the text of the box: where it ends
  function lowestLine(card) {
    let line = null;
    card.querySelectorAll(".reference-title, .reference-authors, .reference-venue, .reference-meta")
      .forEach(function (element) {
        const range = document.createRange();
        range.selectNodeContents(element);
        Array.from(range.getClientRects()).forEach(function (rect) {
          if (rect.width === 0) {
            return;
          }
          if (!line || rect.bottom > line.bottom + 1) {
            line = { top: rect.top, bottom: rect.bottom, right: rect.right };
          } else if (rect.bottom > line.bottom - 1) {
            line.right = Math.max(line.right, rect.right);
          }
        });
      });
    return line;
  }

  function fit() {
    document.querySelectorAll(".reference-item").forEach(function (item) {
      const row = item.querySelector(".reference-tags");
      if (!row) {
        return;
      }
      const more = item.querySelector(".tags-more");
      const box = item.getBoundingClientRect();
      const line = lowestLine(item.querySelector(".reference-card"));
      if (line) {
        row.style.left = Math.max(0, line.right - box.left + GAP) + "px";
      }

      const tags = Array.from(row.querySelectorAll(".tag"));
      tags.forEach(function (tag) {
        tag.hidden = false;
      });
      const gap = parseFloat(getComputedStyle(row).columnGap) || 0;
      const room = row.clientWidth;
      let used = 0;
      let shown = 0;
      tags.forEach(function (tag, index) {
        const width = tag.getBoundingClientRect().width + (index > 0 ? gap : 0);
        if (shown === index && used + width <= room + 0.5) {
          used += width;
          shown += 1;
        }
      });
      tags.forEach(function (tag, index) {
        tag.hidden = index >= shown;
      });
      more.hidden = shown === tags.length;
    });
  }

  fit();
  window.addEventListener("resize", fit);
  if (document.fonts) {
    document.fonts.ready.then(fit);
  }
})();
