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
      : offi ? '<span class="b offi">بث رسمي — افتح القناة</span>'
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

  function open(c) {
    mName.textContent = c.n;
    mMeta.textContent = freqLine(c) + ' · ' + (c.co || '');
    mLink.href = c.y ? ('https://www.youtube.com/channel/' + c.y) : c.ls;
    mLink.textContent = c.y ? 'القناة الرسمية على يوتيوب' : 'صفحة القناة على LyngSat';
    if (c.y && c.lv === 'live' && c.vid && c.emb) {
      player.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + encodeURIComponent(c.vid) + '?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen title="' + esc(c.n) + '"></iframe>';
      mNote.textContent = 'بث مباشر من القناة الرسمية على يوتيوب.';
    } else if (c.y && c.lv === 'live' && c.vid && !c.emb) {
      player.innerHTML = '<div class="nope">البث شغال على يوتيوب بس القناة مانعة عرضه جوه مواقع تانية<br><small>افتحه من اللينك الرسمي تحت.</small></div>';
      mNote.textContent = 'مش بنحط بلاير بديل — اللينك الرسمي تحت.';
    } else if (c.y) {
      player.innerHTML = '<div class="nope">القناة مش بتبث في اللحظة دي<br><small>ليها بث رسمي على يوتيوب، ارجع وقت البث.</small></div>';
      mNote.textContent = 'البث الرسمي موجود بس القناة مش لايف دلوقتي.';
    } else {
      player.innerHTML = '<div class="nope">البث الرسمي مش متاح<br><small>القناة معروضة ببياناتها وترددها ولينك صفحتها الرسمية.</small></div>';
      mNote.textContent = 'مفيش بث رسمي للقناة دي، فمش بنعرض بلاير بديل غير رسمي.';
    }
    modal.hidden = false;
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
