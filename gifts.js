// gifts.js - claims Points gifts sent from Supabase (uses Leaderboard.claimGifts)
(function () {
  function popup(total) {
    var d = document.createElement('div');
    d.textContent = 'You received +' + total.toLocaleString('en-US') + ' Points!';
    d.style.cssText =
      'position:fixed;top:18%;left:50%;transform:translateX(-50%);z-index:99999;' +
      'background:#2f5a40;color:#fff;font:bold 28px sans-serif;padding:18px 32px;' +
      'border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.4);' +
      'transition:opacity .5s;opacity:1;pointer-events:none';
    document.body.appendChild(d);
    setTimeout(function () { d.style.opacity = '0'; }, 3500);
    setTimeout(function () { d.remove(); }, 4100);
  }

  var busy = false;
  function checkGifts() {
    if (busy || !window.Leaderboard || !Leaderboard.claimGifts || !window.Points) return;
    busy = true;
    Leaderboard.claimGifts().then(function (total) {
      if (total > 0) {
        Points.add(total);
        try { window.SFX && SFX.coin(); } catch (e) {}
        popup(total);
      }
    }).catch(function () {}).then(function () { busy = false; });
  }

  window.addEventListener('load', function () { setTimeout(checkGifts, 800); });
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) checkGifts();
  });
})();
