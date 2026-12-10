/* Word highlight: a page opened from a word page (kelime/?w=…) gets ?hl=<word>.
   This script finds the word in the visible text, marks it and scrolls to it, so a click on
   "Geçtiği yerler" lands on the exact spot, not only on the right page.
   Why a retry loop: the pages draw their content after login and data loading, so the word is not there at first.
   It looks for the word itself and, for inflected forms (afgelost, doelpunten), for its first letters. */
(function () {
  var hl = (new URLSearchParams(location.search).get("hl") || "").trim().toLowerCase();
  if (!hl) return;
  // Phrases (in de verdediging schieten): look for the longest word of the phrase
  var base = hl.split(/\s+/).sort(function (a, b) { return b.length - a.length; })[0].replace(/^(de|het|een)$/, "");
  if (base.length < 3) return;
  var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); };
  // whole word first, then the stem (all but the last two letters, at least 4 letters)
  var stem = base.length > 6 ? base.slice(0, base.length - 2) : base;
  var tries = [new RegExp("(^|[^\\p{L}])(" + esc(base) + "\\p{L}*)", "iu"), new RegExp("(^|[^\\p{L}])(" + esc(stem) + "\\p{L}*)", "iu")];
  var SKIP = { SCRIPT: 1, STYLE: 1, MARK: 1, TEXTAREA: 1, INPUT: 1, NOSCRIPT: 1 };

  function find(rx) {
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentElement;
        if (!p || SKIP[p.tagName] || p.closest("#ub, header, nav, .sitebar")) return NodeFilter.FILTER_REJECT;
        // only text the person can see now (not inside a closed section or a hidden pane)
        return p.getClientRects().length && rx.test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    return w.nextNode();
  }
  function mark(node, rx) {
    var m = rx.exec(node.nodeValue); if (!m) return null;
    var start = m.index + m[1].length;
    var range = document.createRange(); range.setStart(node, start); range.setEnd(node, start + m[2].length);
    var el = document.createElement("mark"); el.className = "hl-word";
    el.setAttribute("style", "background:#ffd84d;color:#1d2a4d;border-radius:4px;padding:0 3px;box-shadow:0 0 0 3px rgba(255,216,77,.45)");
    range.surroundContents(el); return el;
  }
  var done = false, n = 0;
  function attempt() {
    if (done) return;
    for (var i = 0; i < tries.length; i++) {
      var node = find(tries[i]);
      if (node) { var el = mark(node, tries[i]); if (el) { done = true; el.scrollIntoView({ block: "center", behavior: "smooth" }); return; } }
    }
    if (++n < 40) setTimeout(attempt, 300);   // about 12 seconds
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", attempt); else attempt();
})();
