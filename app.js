/* Nova TV — دليل قنوات النيل سات + بث رسمي */
(function () {
  var CH = [], state = { q: '', cat: 'الكل' };
  var grid = document.getElementById('grid'),
      cats = document.getElementById('cats'),
      stats = document.getElementById('stats'),
      empty = document.getElementById('empty'),
      modal = document.getElementById('modal'),
      player = document.getElementById('player'),
      mName = document.getElementById('mName'),
      mMeta = document.getElementById('mMeta'),
      mNote = document.getElementById('mNote'),
      mLink = document.getElementById('mLink'),
      q = document.getElementById('q');

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (m) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]; }); }
  function freqLine(c) { return c.f + ' ' + c.p + ' · ' + (c.s || '—') + ' · ' + (c.e || '—') + ' · ' + c.sat; }
  function freqShort(c) { return c.f + ' ' + c.p + ' · ' + (c.s || '—'); }

  function catCounts() {
    var m = {};
    CH.forEach(function (c) { m[c.c] = (m[c.c] || 0) + 1; });
    return m;
  }

  function paintCats() {
    var counts = catCounts(), order = ['الكل', 'أخبار', 'رياضة', 'دينية', 'أفلام', 'دراما', 'منوعات', 'أطفال', 'وثائقية', 'موسيقى', 'عام'];
    var keys = order.filter(function (k) { return k === 'الكل' || counts[k]; });
    Object.keys(counts).forEach(function (k) { if (keys.indexOf(k) < 0) keys.push(k); });
    cats.innerHTML = keys.map(function (k) {
      var n = k === 'الكل' ? CH.length : counts[k];
      return '<button class="chip' + (state.cat === k ? ' on' : '') + '" data-cat="' + esc(k) + '">' + esc(k) + '<b>' + n + '</b></button>';
    }).join('');
    Array.prototype.forEach.call(cats.querySelectorAll('.chip'), function (b) {
      b.onclick = function () { state.cat = b.dataset.cat; paintCats(); paint(); };
    });
  }

  function matches(c) {
    if (state.cat !== 'الكل' && c.c !== state.cat) return false;
    if (!state.q) return true;
    var t = (c.n + ' ' + c.c + ' ' + c.f + ' ' + c.sat).toLowerCase();
    return state.q.split(/\s+/).every(function (w) { return t.indexOf(w) >= 0; });
  }

  function card(c) {
    var live = c.lv === 'live' && c.emb, offi = !!c.y;
    var badge = live ? '<span class="b live">بث مباشر متأكد</span>'
      : offi ? '<span class="b offi">بث رسمي</span>'
      : '<span class="b no">البث الرسمي مش متاح</span>';
    var av = c.av ? '<img class="av" loading="lazy" src="' + esc(c.av) + '" alt="">'
      : '<span class="av">' + esc(c.n.trim().charAt(0)) + '</span>';
    return '<article class="card' + (offi ? '' : ' off') + '" data-i="' + CH.indexOf(c) + '">' + av +
      '<div class="card-body"><h3 title="' + esc(c.n) + '">' + esc(c.n) + '</h3>' +
      '<div class="freq">' + esc(freqShort(c)) + '</div>' +
      '<div class="satname">' + esc(c.sat) + '</div>' +
      '<div class="badges">' + badge + '</div></div></article>';
  }

  function paint() {
    var list = CH.filter(matches);
    list.sort(function (a, b) { return (b.lv === 'live') - (a.lv === 'live') || (!!b.y) - (!!a.y) || a.n.localeCompare(b.n, 'ar'); });
    grid.innerHTML = list.slice(0, 240).map(card).join('');
    empty.hidden = list.length > 0;
    var liveN = CH.filter(function (c) { return c.lv === 'live' && c.emb; }).length,
        offN = CH.filter(function (c) { return !!c.y; }).length;
    stats.innerHTML = 'الدليل فيه <b>' + CH.length + '</b> قناة · <b>' + offN + '</b> ليها بث رسمي · <b>' + liveN + '</b> بتبث دلوقتي'
      + (list.length !== CH.length ? ' · ظاهر <b>' + list.length + '</b>' : '');
    bindCards();
  }

  function bindCards() {
    Array.prototype.forEach.call(grid.querySelectorAll('.card'), function (el) {
      var c = CH[+el.dataset.i];
      el.onclick = function () { open(c); };
    });
  }

  var ytPromise = null;
  function loadYT() {
    if (window.YT && window.YT.Player) return Promise.resolve();
    if (ytPromise) return ytPromise;
    ytPromise = new Promise(function (res) {
      var prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = function () { if (prev) prev(); res(); };
      var s = document.createElement('script');
      s.src = 'https://www.youtube.com/iframe_api';
      document.head.appendChild(s);
      setTimeout(res, 6000); // never block the modal on the API
    });
    return ytPromise;
  }

  function posterOf(c) {
    return (c.last && c.last[0]) ? 'https://i.ytimg.com/vi/' + encodeURIComponent(c.last[0].v) + '/mqdefault.jpg' : '';
  }

  function videosBlock(c) {
    if (!c.last || !c.last.length) return '';
    return '<h3 class="last-h">آخر فيديوهات ' + esc(c.n) + '</h3><div class="vids">'
      + c.last.map(function (v) {
          return '<a class="vid" href="https://www.youtube.com/watch?v=' + encodeURIComponent(v.v) + '" target="_blank" rel="noopener">'
            + '<img loading="lazy" src="https://i.ytimg.com/vi/' + encodeURIComponent(v.v) + '/mqdefault.jpg" alt="">'
            + '<span class="vid-t">' + esc(v.t) + '</span><span class="vid-d">' + esc(v.d) + '</span></a>';
        }).join('') + '</div>';
  }

  function open(c) {
    mName.textContent = c.n;
    mMeta.textContent = freqLine(c) + (c.co ? ' · ' + c.co : '');
    mLink.href = c.y ? ('https://www.youtube.com/channel/' + c.y) : c.ls;
    mLink.textContent = c.y ? 'القناة الرسمية على يوتيوب' : 'صفحة القناة على LyngSat';
    var official = c.y ? 'https://www.youtube.com/channel/' + c.y + '/live' : '';
    var html = '';
    if (c.y) {
      var poster = posterOf(c);
      html += '<div id="liveBox">'
        + '<div class="player" id="playerHost">'
        + (poster ? '<img class="poster" src="' + esc(poster) + '" alt="">' : '')
        + '<span class="pl-tag">بث رسمي</span>'
        + '</div>'
        + '<a class="watch" href="' + official + '" target="_blank" rel="noopener">'
        + '<span class="watch-ico">▶</span><span><b>شوف البث الرسمي</b><small>بيفتح على يوتيوب — القناة الرسمية</small></span></a>'
        + '</div>';
      html += '<div id="fallBox" hidden>' + (poster ? '<img class="fall-poster" src="' + esc(poster) + '" alt="">' : '') + videosBlock(c) + '</div>';
      mNote.textContent = 'بنحاول نشغّل البث الرسمي جوه الصفحة — لو مش متاح، آخر الفيديوهات تحت.';
    } else {
      html += '<div class="nope">البث الرسمي مش متاح<br><small>القناة معروضة ببياناتها وترددها.</small></div>';
      mNote.textContent = 'مفيش مصدر رسمي للقناة دي، فمفيش بلاير بديل.';
    }
    player.innerHTML = html;
    player.className = 'player-box';
    modal.hidden = false;
    if (c.y) mountLive(c);
  }

  function mountLive(c) {
    var host = document.getElementById('playerHost');
    var fall = document.getElementById('fallBox');
    var note = document.getElementById('mNote');
    if (!host) return;
    var settled = false, timer = null;
    function useFallback(why) {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      host.innerHTML = '';
      host.hidden = true;
      fall.hidden = false;
      note.textContent = why === 'embed'
        ? 'القناة مش بتسمح بالعرض جوه مواقع تانية — استخدم زرار البث الرسمي، وتحت آخر الفيديوهات.'
        : 'البث مش شغال دلوقتي جوه الصفحة — تحت آخر الفيديوهات وزرار البث الرسمي.';
    }
    timer = setTimeout(function () { useFallback('offline'); }, 8000);
    var shownAt = Date.now();
    function later(why) {
      var wait = Math.max(0, 1400 - (Date.now() - shownAt));
      setTimeout(function () { useFallback(why); }, wait);
    }
    loadYT().then(function () {
      if (!window.YT || !window.YT.Player) { later('offline'); return; }
      var iframe = document.createElement('iframe');
      iframe.src = 'https://www.youtube-nocookie.com/embed/live_stream?channel=' + encodeURIComponent(c.y)
        + '&autoplay=1&rel=0&enablejsapi=1&origin=' + encodeURIComponent(location.origin);
      iframe.allow = 'autoplay; encrypted-media; picture-in-picture';
      iframe.setAttribute('allowfullscreen', '');
      iframe.title = c.n;
      host.appendChild(iframe);
      try {
        new window.YT.Player(iframe, {
          events: {
            onReady: function (e) { try { e.target.playVideo(); } catch (x) {} },
            onStateChange: function (e) {
              if (e.data === 1) { settled = true; clearTimeout(timer); var p = host.querySelector('.poster'); if (p) p.remove(); var t = host.querySelector('.pl-tag'); if (t) t.remove(); }
            },
            onError: function () { later('embed'); }
          }
        });
      } catch (err) { later('embed'); }
    });
  }

  function close() { modal.hidden = true; player.innerHTML = ''; }

  document.getElementById('mClose').onclick = close;
  modal.onclick = function (e) { if (e.target === modal) close(); };
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !modal.hidden) close(); });

  var t;
  q.oninput = function () {
    clearTimeout(t);
    t = setTimeout(function () { state.q = q.value.trim().toLowerCase(); paint(); }, 120);
  };

  fetch('channels.json', { cache: 'no-cache' })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      CH = data;
      paintCats(); paint();
    })
    .catch(function () {
      stats.textContent = 'تعذّر تحميل الدليل — حدّث الصفحة.';
    });
})();
