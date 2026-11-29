// Short messages (flash category "toast", for example "Notes saved") are
// shown for 3 seconds, then faded out and removed.
(function () {
  document.querySelectorAll(".flash.toast").forEach(function (message) {
    setTimeout(function () {
      message.classList.add("hiding");
      setTimeout(function () {
        message.remove();
      }, 400);
    }, 3000);
  });
})();
