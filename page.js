/* Support, Privacy, Terms, Refunds: the same asterisk and circles as the homepage */
(function () {
  "use strict";
  var $ = function (i) { return document.getElementById(i); };
  var s = document.documentElement, ast = $("ast"), pt = $("pt"), dot = pt.firstElementChild, discs = $("discs"), open = false;
  var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  var io = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  var CUT = [[0, .16], [9, 1.08], [9, -1.08], [0, -.16]], D = Math.PI / 180, seen = new Map();
  var A = { turn: -90, drift: 0, x: 0 }, P = { turn: 0, drift: 0, x: 0 };
  function draw(svg, m) {
    var key = m.turn + "|" + m.drift + "|" + m.x;
    if (seen.get(svg) === key) return;
    seen.set(svg, key);
    var cs = Math.cos(m.turn * D), sn = Math.sin(m.turn * D), x = m.x, o = "";
    for (var k = 0; k < 6; k++) {
      var up = k % 3 === 0, len = up ? 1 - x : 1;
      if (len < .03) continue;
      var a = (90 + k * 60 + (up ? 0 : x * 15 * (k === 1 || k === 4 ? -1 : 1)) + m.drift) * D, c = Math.cos(a), n = Math.sin(a);
      o += "M" + CUT.map(function (q) {
        var w = Math.sign(q[1]) * (Math.abs(q[1]) * (1 - x) + .62 * x), X = c * q[0] * len - n * w, Y = n * q[0] * len + c * w, f = 1 / (1 + X * sn * .018);
        return (11 + X * cs * f).toFixed(2) + " " + (11 - Y * f).toFixed(2);
      }).join("L") + "Z";
    }
    var l = svg.firstElementChild;
    l.setAttribute("d", o);
    l.style.strokeWidth = (.55 + (1 - Math.abs(cs)) * .35).toFixed(2);
  }

  function tween(stop, ms, f, e) {
    return new Promise(function (ok) {
      var t0 = performance.now();
      (function go(t) {
        if (stop()) return;
        var k = Math.min(1, Math.max(0, (t - t0) / ms));
        f((e || io)(k));
        if (k < 1) requestAnimationFrame(go); else ok();
      })(t0);
    });
  }
  var last = performance.now(), drifting = false;
  requestAnimationFrame(function loop(t) {
    var dt = Math.min(50, t - last);
    last = t;
    if (!calm) { if (drifting) A.drift += dt * 360 / 28000; if (!open) P.drift += dt * 360 / 28000; }
    if (ast.getBoundingClientRect().bottom > 0) draw(ast, A);
    draw(dot, P);
    requestAnimationFrame(loop);
  });
  function roll(show) {
    discs.style.visibility = "visible";
    var W = s.clientWidth, all = Array.from(discs.children), cols = Math.max(1, Math.round(discs.clientWidth / (all[0].offsetWidth + 10)));
    all.forEach(function (d, i) {
      var w = d.offsetWidth, x = d.offsetLeft + discs.offsetLeft, far = show ? -(x + w + 20) : W - x + 20;
      var off = "translateX(" + far + "px) rotate(" + (-30 + far / (Math.PI * w) * 360) + "deg)", on = "translateX(0px) rotate(-30deg)";
      var lag = (cols - 1 - i % cols) * 90 + (show ? Math.floor(i / cols) * 60 : 0);
      d.getAnimations().forEach(function (a) { a.cancel(); });
      d.animate({ transform: show ? [off, on] : [on, off] }, { duration: calm ? 1 : show ? 950 : 620, delay: calm ? 0 : lag, easing: show ? "cubic-bezier(.16,.8,.24,1)" : "cubic-bezier(.6,0,.9,.5)", fill: "both" });
    });
  }
  var mId = 0;
  function menu(to, focus) {
    if (to === open) return;
    open = to;
    discs.inert = !to;
    $("veil").hidden = !to;
    pt.setAttribute("aria-expanded", to);
    pt.setAttribute("aria-label", to ? "Close menu" : "Open menu");
    roll(to);
    var id = ++mId, x = P.x, r = P.drift, home = to ? Math.round(r / 180) * 180 : r;
    tween(function () { return id !== mId; }, calm ? 1 : 480, function (k) { P.x = x + ((to ? 1 : 0) - x) * k; if (to) P.drift = r + (home - r) * k; });
    if (focus) (to ? discs.firstElementChild : pt).focus({ preventScroll: true });
  }
  pt.addEventListener("click", function (e) { menu(!open, e.detail === 0); });
  $("veil").addEventListener("click", function () { menu(false); });
  addEventListener("keydown", function (e) { if (e.key === "Escape" && open) menu(false, true); });

  discs.addEventListener("click", function (e) { if (e.target.closest("a")) menu(false); });
  addEventListener("resize", function () { if (!open) discs.style.visibility = "hidden"; });
  discs.inert = true;
  pt.hidden = false;
  tween(function () { return false; }, calm ? 1 : 2400, function (k) { A.turn = -90 + 450 * k; }).then(function () { drifting = true; });
  function show(e, ms, delay) {
    e.animate([{ opacity: 0, transform: "translateY(14px)" }, { opacity: 1, transform: "none" }], { duration: calm ? 1 : ms, delay: calm ? 0 : delay, easing: "cubic-bezier(.2,.75,.2,1)", fill: "backwards" });
  }
  if (!document.body.classList.contains("entry")) {
    show(document.querySelector(".big"), 800, 80);
    show(document.querySelector(".under"), 800, 260);
    return;
  }

  /* The link page opens like the app: the name comes down, the line types itself. The button is there almost at once. */
  if (calm) return;
  var lock = document.querySelector(".lock"), what = $("what"), text = what.textContent;
  var up = Math.min(0, innerHeight * .32 - lock.offsetHeight / 2 - lock.offsetTop);
  lock.animate([{ transform: "translateY(" + up + "px)" }, { transform: "none" }], { duration: 1400, easing: "cubic-bezier(.65,0,.35,1)", fill: "backwards" });
  if (!$("app").hidden) show($("app"), 600, 350);
  what.setAttribute("aria-label", text);
  what.textContent = "";
  Array.from(text).forEach(function (c, n) {
    var i = document.createElement("i");
    i.className = "off"; i.textContent = c;
    what.append(i);
    setTimeout(function () { i.className = ""; }, 700 + n * 27);
  });
  setTimeout(function () { what.textContent = text; what.removeAttribute("aria-label"); }, 750 + text.length * 27);
})();
