// Counts page views and clicks as daily totals. No cookies, no IDs, no IP addresses stored. See privacy.html.
(function () {
  if (location.hostname !== 'a-nkt.github.io' || navigator.doNotTrack === '1' || navigator.globalPrivacyControl) return;
  var page = location.pathname.replace(/^\/agentmeter\//, '').replace(/index\.html$/, '');
  var ref = '';
  try { ref = new URL(document.referrer).hostname; } catch (e) {}
  var inside = ref === location.hostname;
  // ?from=devto などで、参照元が渡らない場所からの訪問も分ける
  var from = new URLSearchParams(location.search).get('from') || (inside ? '' : ref);
  function send(e) {
    try { navigator.sendBeacon('https://agentmeter-stats.ai-agent-app.workers.dev/e', JSON.stringify({ e: e, p: page, r: from.slice(0, 60) })); } catch (x) {}
  }
  send('view');
  if (!inside) send('visit');
  document.addEventListener('click', function (ev) {
    if (ev.target.closest && ev.target.closest('button[data-copy]')) return send('copy');
    var a = ev.target.closest && ev.target.closest('a');
    if (!a) return;
    if (a.hostname === 'buy.stripe.com') send('buy');
    else if (a.href.indexOf('github.com/A-nkt/agentmeter/releases') > 0) send('download');
  });
  document.addEventListener('copy', function () {
    if (/install\.sh|brew /.test(String(getSelection())) && !/uninstall\.sh/.test(String(getSelection()))) send('copy');
  });
})();
