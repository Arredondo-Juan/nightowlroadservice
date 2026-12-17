// Night Owl Roadside Assistance: live "open now" status based on Central Time.
(function () {
  // Business hours, Central Time. Each entry: [dayOfWeek (0 = Sunday), startHour, endHour].
  // Hours that run past midnight are split into two entries.
  //   Wed–Fri nights: 8 PM – 4 AM. Saturday night: 10 PM – 5 AM. Closed Sun–Tue nights.
  var HOURS = [
    [3, 20, 24], [4, 0, 4],
    [4, 20, 24], [5, 0, 4],
    [5, 20, 24], [6, 0, 4],
    [6, 22, 24], [0, 0, 5]
  ];
  var TZ = 'America/Chicago';
  var DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

  function centralNow() {
    var parts = new Intl.DateTimeFormat('en-US', {
      timeZone: TZ, weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23'
    }).formatToParts(new Date());
    var get = function (t) { return parts.find(function (p) { return p.type === t; }).value; };
    var day = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(get('weekday'));
    return { day: day, mins: (+get('hour') % 24) * 60 + (+get('minute')) };
  }

  function fmtHour(h) {
    h = h % 24;
    if (h === 0) return '12 AM';
    if (h === 12) return '12 PM';
    return h < 12 ? h + ' AM' : (h - 12) + ' PM';
  }

  // The hour an overnight shift ends on the morning of `day`, or 0 if no shift runs into that morning.
  function morningEnd(day) {
    for (var i = 0; i < HOURS.length; i++) if (HOURS[i][0] === day && HOURS[i][1] === 0) return HOURS[i][2];
    return 0;
  }

  function status() {
    var now = centralNow();
    var weekMins = now.day * 1440 + now.mins;
    // Find whether we are inside a window, or the next opening.
    var best = null;
    for (var i = 0; i < HOURS.length; i++) {
      var s = HOURS[i][0] * 1440 + HOURS[i][1] * 60;
      var e = HOURS[i][0] * 1440 + HOURS[i][2] * 60;
      if (weekMins >= s && weekMins < e) {
        // Closing time: follow into a continuing window (e.g. 9 PM → midnight → 5 AM).
        var close = HOURS[i][2];
        if (close === 24) close = morningEnd((HOURS[i][0] + 1) % 7) || 0;
        return { open: true, text: 'Open now, until ' + fmtHour(close) + ' Central', now: 'Open right now, until ' + fmtHour(close) + '.' };
      }
      var until = (s - weekMins + 7 * 1440) % (7 * 1440);
      if (best === null || until < best.until) best = { until: until, day: HOURS[i][0], hour: HOURS[i][1] };
    }
    var when = best.day === now.day && best.until < 1440 ? 'today'
      : best.until < 2 * 1440 && best.day === (now.day + 1) % 7 ? 'tomorrow' : DAYS[best.day];
    return { open: false, text: 'Closed now. Opens ' + when + ' at ' + fmtHour(best.hour) + '.', now: 'Closed now. Next shift starts ' + when + ' at ' + fmtHour(best.hour) + '.' };
  }

  function render() {
    var s = status();
    document.querySelectorAll('[data-status]').forEach(function (el) {
      el.classList.toggle('is-open', s.open);
      el.classList.toggle('is-closed', !s.open);
      el.querySelector('[data-status-text]').textContent = s.text;
    });
    var now = document.querySelector('[data-now]');
    if (now) now.textContent = s.now;
    // Rows are "nights": before closing time, it's still the previous night's shift.
    var c = centralNow();
    var today = c.mins < (morningEnd(c.day) || 4) * 60 ? (c.day + 6) % 7 : c.day;
    document.querySelectorAll('.hours tr').forEach(function (tr) {
      tr.classList.toggle('today', +tr.getAttribute('data-day') === today);
    });
  }

  try {
    render();
    setInterval(render, 60 * 1000);
  } catch (e) {
    document.querySelectorAll('[data-status]').forEach(function (el) { el.hidden = true; });
  }

  // Price list: pointing at (or focusing) a row shows its drawing and price in the moon.
  // Each row is also a link that starts a text for that job.
  var pic = document.querySelector('[data-preview-pic]');
  var price = document.querySelector('[data-preview-price]');
  var items = document.querySelectorAll('.menu-item');
  var swapTimer;
  function show(item) {
    if (!pic || item.classList.contains('is-active')) return;
    items.forEach(function (i) { i.classList.toggle('is-active', i === item); });
    pic.classList.add('is-swapping');
    clearTimeout(swapTimer);
    swapTimer = setTimeout(function () {
      pic.querySelector('use').setAttribute('href', '#' + item.getAttribute('data-pic'));
      price.textContent = item.getAttribute('data-price');
      pic.classList.remove('is-swapping');
    }, 140);
  }
  items.forEach(function (item) {
    item.addEventListener('mouseenter', function () { show(item); });
    item.addEventListener('focusin', function () { show(item); });
  });

  // Questions: one card open at a time.
  var cards = document.querySelectorAll('[data-faq] details');
  cards.forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (d.open) cards.forEach(function (o) { if (o !== d) o.open = false; });
    });
  });

  // Entrances: the parts of each section rise in, staggered, once.
  var parts = document.querySelectorAll(
    '.hero-copy > *, main h2, .section-lead, .menu-item, .pay, .preview, .now, .now-sub, .hours, ' +
    '.towns li, .map, .how-intro p, .stages li, .faq details, .coupon, .footer-mark, .footer-row');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.classList.add('js');
    var groups = new Map();
    parts.forEach(function (el) {
      var sec = el.closest('section, footer');
      var n = groups.get(sec) || 0;
      groups.set(sec, n + 1);
      el.setAttribute('data-reveal', '');
      el.style.setProperty('--i', Math.min(n, 8));
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    parts.forEach(function (el) { io.observe(el); });
  }

  // Phone call bar: hidden while the hero's own call buttons are on screen.
  var bar = document.querySelector('[data-callbar]');
  var heroCta = document.querySelector('.hero-cta');
  if (bar && heroCta && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (e) {
      bar.classList.toggle('is-hidden', e[0].isIntersecting);
    }).observe(heroCta);
  }

  var y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();
