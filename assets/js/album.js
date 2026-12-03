// Photos page: clicking a pile opens that place's photos in a pop-up you can
// scroll through. Without JavaScript the pile simply links to the place's page.
document.addEventListener("click", function (event) {
  var opener = event.target.closest("[data-album]");
  if (opener) {
    var album = document.getElementById(opener.dataset.album);
    if (album && album.showModal) {
      event.preventDefault();
      album.showModal();
      album.scrollTop = 0;
    }
    return;
  }
  // Close on the close button, or on a click outside the pop-up.
  var dialog = event.target.closest("dialog.album");
  if (dialog && (event.target === dialog || event.target.closest(".album-close"))) dialog.close();
});
