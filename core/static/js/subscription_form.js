(function(){
  function qs(sel){ return document.querySelector(sel); }
  function byId(id){ return document.getElementById(id); }
  function byName(name){ return document.querySelector('[name="'+name+'"]'); }

  const cycle = byName('billing_cycle_type');
  const rowDaily = document.querySelector('.row-daily');
  const rowMonthly = document.querySelector('.row-monthly');
  const rowDate = document.querySelector('.row-date');

  function clearInput(el){
    if (!el) return;
    el.value = '';
  }

  function updateVisibility(isChangeEvent){
    const v = cycle ? Number(cycle.value) : null; // 0:N日,1:月末,2:月初,3:毎月同日
    const dailyInput = byName('billing_daily_cycle');
    const monthlyInput = byName('billing_monthly_cycle');
    const dateInput = byName('billing_date');

    const showDaily = (v === 0);
    const showMonthly = (v === 1 || v === 2);
    const showDate = (v === 3);

    if (rowDaily) {
      rowDaily.style.display = showDaily ? '' : 'none';
      if (!showDaily && isChangeEvent) clearInput(dailyInput);
    }
    if (rowMonthly) {
      rowMonthly.style.display = showMonthly ? '' : 'none';
      if (!showMonthly && isChangeEvent) clearInput(monthlyInput);
    }
    if (rowDate) {
      rowDate.style.display = showDate ? '' : 'none';
      if (!showDate && isChangeEvent) clearInput(dateInput);
    }
  }

  if (cycle){
    cycle.addEventListener('change', function(){ updateVisibility(true); });
    updateVisibility(false);
  }

  // date-time picker open button
  document.addEventListener('click', function(e){
    const btn = e.target.closest('.open-picker');
    if (!btn) return;
    const target = btn.getAttribute('data-target');
    const input = byId(target);
    if (!input) return;
    try { if (typeof input.showPicker === 'function') { input.showPicker(); return; } } catch(e) {}
    input.focus();
  });

  // Client-side validation that mirrors models/subscription.py clean()
  function clearInlineErrors(form){
    form.querySelectorAll('.error-inline').forEach(el => el.remove());
  }
  function setInlineError(input, message){
    if (!input) return;
    const span = document.createElement('div');
    span.className = 'error-inline';
    span.textContent = message;
    // Insert after input
    input.parentNode.appendChild(span);
  }

  const formEl = document.querySelector('form');
  if (formEl){
    formEl.addEventListener('submit', function(e){
      clearInlineErrors(formEl);
      let hasError = false;
      const v = cycle ? Number(cycle.value) : null; // 0:N日,1:月末,2:月初,3:毎月同日
      const daily = byName('billing_daily_cycle');
      const monthly = byName('billing_monthly_cycle');
      const date = byName('billing_date');

      function isEmpty(el){ return !el || el.value === '' || el.value === null; }
      function asInt(el){ try { return parseInt(el.value, 10); } catch(_) { return NaN; } }

      if (v === 0){
        if (isEmpty(daily)){
          setInlineError(daily, 'N日ごとの場合は日数を入力してください。');
          hasError = true;
        } else {
          const n = asInt(daily);
          if (!Number.isInteger(n) || n <= 0){
            setInlineError(daily, '1以上の整数を入力してください。');
            hasError = true;
          }
        }
      }

      if (v === 1 || v === 2){
        if (isEmpty(monthly)){
          setInlineError(monthly, '月末/月初の場合は月間請求間隔を入力してください。');
          hasError = true;
        } else {
          const m = asInt(monthly);
          if (!Number.isInteger(m) || m <= 0){
            setInlineError(monthly, '1以上の整数を入力してください。');
            hasError = true;
          }
        }
      }

      if (v === 3){
        if (isEmpty(date)){
          setInlineError(date, '毎月同日の場合は請求日(1-28)を入力してください。');
          hasError = true;
        } else {
          const d = asInt(date);
          if (!Number.isInteger(d) || d < 1 || d > 28){
            setInlineError(date, '1から28の範囲で入力してください。');
            hasError = true;
          }
        }
      }

      if (hasError){
        e.preventDefault();
        // Ensure relevant rows are visible so errors are readable
        updateVisibility();
      }
    });
  }
})();
