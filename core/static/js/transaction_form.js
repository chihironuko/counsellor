(function(){
  function byName(name){ return document.querySelector('[name="'+name+'"]'); }
  const sel = byName('category_id');
  const dep = byName('deposit_amount');
  const wit = byName('withdrawal_amount');
  const inc = byName('income_category');
  const metaArr = (window.CATEGORIES_META || []).slice();
  const meta = {};
  metaArr.forEach(m => { meta[m.id] = m.category_type; });

  // カテゴリのグルーピングはサーバ側(Form)で実施（A案）。

  function enableFields(opts){
    const allowDeposit = !!opts.deposit;
    const allowWithdrawal = !!opts.withdrawal;
    dep.disabled = !allowDeposit; if (!allowDeposit) dep.value = '';
    wit.disabled = !allowWithdrawal; if (!allowWithdrawal) wit.value = '';
  }

  // 金額入力によるカテゴリの表示分けは行わない

  function applyFieldsByCategory(){
    if (!sel) return;
    const val = sel.value ? Number(sel.value) : null;
    const types = val != null ? meta[val] : null;
    if (!types){ enableFields({deposit:true, withdrawal:true}); return; }
    const has0 = types.indexOf(0) !== -1;
    const has1 = types.indexOf(1) !== -1;
    const has2 = types.indexOf(2) !== -1;
    if (has2 || (has0 && has1)){
      enableFields({deposit:true, withdrawal:true});
    } else if (has0){
      enableFields({deposit:true, withdrawal:false});
    } else if (has1){
      enableFields({deposit:false, withdrawal:true});
    } else {
      enableFields({deposit:true, withdrawal:true});
    }

    // 所得分類: 収支分類に0(収入)が含まれる時のみ選択可・必須
    if (inc){
      if (has0){
        inc.disabled = false;
        inc.required = true;
      } else {
        inc.value = '';
        inc.disabled = true;
        inc.required = false;
      }
    }
  }

  function onChange(){
    applyFieldsByCategory();
  }

  // クライアント側のグルーピング（B案）は無効化。

  if (sel && dep && wit){
    sel.addEventListener('change', onChange);
    // 金額入力でカテゴリは絞り込まないが、無効項目の同期は維持したい場合は以下を有効化
    dep.addEventListener('input', applyFieldsByCategory);
    wit.addEventListener('input', applyFieldsByCategory);
    // initial
    onChange();
  }
})();
