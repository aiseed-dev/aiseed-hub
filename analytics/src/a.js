(function() {
  var d = document.currentScript.dataset;
  var s = d.site;
  if (!s) return;

  var u = new URL(location.href);
  var r = u.searchParams.get('ref') || (document.referrer ? 'referral' : 'direct');
  var p = u.searchParams.get('p') || null;

  var data = {
    s: s,
    p: location.pathname,
    r: r,
    pr: p,
    t: Math.floor(Date.now() / 1000),
    w: screen.width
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
