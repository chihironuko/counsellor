(function () {
  function getParam(name) {
    const params = new URLSearchParams(window.location.search);
    return params.get(name);
  }

  function removeParam(name) {
    const url = new URL(window.location.href);
    url.searchParams.delete(name);
    window.history.replaceState({}, document.title, url.toString());
  }

  document.addEventListener('DOMContentLoaded', function () {
    var flag = getParam('logged_out');
    if (flag === '1') {
      var popup = document.getElementById('logout-popup');
      if (popup) {
        popup.classList.add('show');
        setTimeout(function () {
          popup.classList.remove('show');
        }, 5000);
      }
      // Clean up the URL so refresh doesn't re-show the popup
      removeParam('logged_out');
    }
  });
})();

