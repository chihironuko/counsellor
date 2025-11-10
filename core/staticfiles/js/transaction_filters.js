(function(){
  function qs(sel){ return document.querySelector(sel); }
  function byName(name){ return document.querySelector('[name="'+name+'"]'); }
  function openPicker(input){
    if (!input) return;
    try {
      if (typeof input.showPicker === 'function') {
        input.showPicker();
        return;
      }
    } catch (e) {}
    // Fallback: focus to hint the native UI
    input.focus();
  }

  document.addEventListener('click', function(e){
    const btn = e.target.closest('.open-picker');
    if (!btn) return;
    const targetName = btn.getAttribute('data-target');
    const input = byName(targetName);
    openPicker(input);
  });
})();

