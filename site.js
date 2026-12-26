// インストールのコマンドのコピーボタン
document.addEventListener('click', function (ev) {
  var b = ev.target.closest && ev.target.closest('button[data-copy]');
  if (!b || !navigator.clipboard) return;
  navigator.clipboard.writeText(b.dataset.copy).then(function () {
    var label = b.textContent;
    if (label === b.dataset.done) return;
    b.textContent = b.dataset.done;
    setTimeout(function () { b.textContent = label; }, 1500);
  });
});
