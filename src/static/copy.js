// Each button with data-copy-target (copy bibtex, and copy of each citation
// style) copies the text of the element named in it to the clipboard and
// shows "copied" for a moment.
(function () {
  const buttons = document.querySelectorAll("[data-copy-target]");

  function copyWithSelection(text) {
    // for browsers and pages (plain http) without the clipboard API
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    const copied = document.execCommand("copy");
    document.body.removeChild(area);
    return copied ? Promise.resolve() : Promise.reject(new Error("copy failed"));
  }

  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function () {
        return copyWithSelection(text);
      });
    }
    return copyWithSelection(text);
  }

  buttons.forEach(function (button) {
    const target = document.getElementById(button.dataset.copyTarget);
    const originalLabel = button.textContent;
    let timer = null;

    function showLabel(label) {
      // the button keeps its size while the shorter or longer text is shown
      if (timer === null) {
        const size = button.getBoundingClientRect();
        button.style.width = size.width + "px";
        button.style.height = size.height + "px";
      }
      button.textContent = label;
      window.clearTimeout(timer);
      timer = window.setTimeout(function () {
        button.textContent = originalLabel;
        button.style.width = "";
        button.style.height = "";
        timer = null;
      }, 2000);
    }

    button.addEventListener("click", function () {
      copy(target.textContent).then(
        function () { showLabel("copied"); },
        function () { showLabel("copy failed"); }
      );
    });
  });
})();
