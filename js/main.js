// Night Owl Roadside Assistance: live "open now" status based on Central Time.
(function () {
  // Business hours, Central Time. Each entry: [dayOfWeek (0 = Sunday), startHour, endHour].
  // Hours that run past midnight are split into two entries.
  //   Wed–Sat nights: 8 PM – 4 AM (the next morning). Closed Sun–Tue nights.
  var HOURS = [
    [3, 20, 24], [4, 0, 4],
    [4, 20, 24], [5, 0, 4],
    [5, 20, 24], [6, 0, 4],
    [6, 20, 24], [0, 0, 4]
  ];
  var CLOSE_HOUR = 4; // when an overnight shift ends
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
        if (close === 24) close = CLOSE_HOUR;
        return { open: true, text: 'Open now · until ' + fmtHour(close) + ' Central' };
      }
      var until = (s - weekMins + 7 * 1440) % (7 * 1440);
      if (best === null || until < best.until) best = { until: until, day: HOURS[i][0], hour: HOURS[i][1] };
    }
    var when = best.day === now.day && best.until < 1440 ? 'today'
      : best.until < 2 * 1440 && best.day === (now.day + 1) % 7 ? 'tomorrow' : DAYS[best.day];
    return { open: false, text: 'Closed now · opens ' + when + ' at ' + fmtHour(best.hour) };
  }

  function render() {
    var s = status();
    document.querySelectorAll('[data-status]').forEach(function (el) {
      el.classList.toggle('is-open', s.open);
      el.classList.toggle('is-closed', !s.open);
      el.querySelector('[data-status-text]').textContent = s.text;
    });
    // Rows are "nights": before closing time, it's still the previous night's shift.
    var c = centralNow();
    var today = c.mins < CLOSE_HOUR * 60 ? (c.day + 6) % 7 : c.day;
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

  var y = document.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();
