(function() {
  var d = document.currentScript.dataset;
  var s = d.site;
  if (!s) return;

  // Anonymous session-scoped visitor ID (no cookies, cleared on tab close)
  var vid = sessionStorage.getItem('_av');
  if (!vid) {
    vid = Math.random().toString(36).slice(2) + Math.random().toString(36).slice(2);
    sessionStorage.setItem('_av', vid);
  }

  var u = new URL(location.href);
  var r = u.searchParams.get('ref') || (document.referrer ? 'referral' : 'direct');
  var p = u.searchParams.get('p') || null;

  var data = {
    s: s,
    p: location.pathname,
    r: r,
    pr: p,
    t: Math.floor(Date.now() / 1000),
    w: screen.width,
    v: vid
  };

  var url = 'https://hub.aiseed.jp/api/v1/analytics/collect';
  var body = JSON.stringify(data);

  // sendBeacon が使えれば使う（ページ離脱時も確実）
  if (navigator.sendBeacon) {
    navigator.sendBeacon(url, new Blob([body], { type: 'application/json' }));
  } else {
    fetch(url, { method: 'POST', body: body, keepalive: true });
  }
})();
