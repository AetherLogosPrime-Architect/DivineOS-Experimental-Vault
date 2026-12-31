#!/usr/bin/env python
"""Put a short version Dad can read at the top of the System Map page.

Dad, October to December: "the map is unreadable for me" and, many times over, a simple version with each part marked
working only with proof. This adds one plain box per area with a bar. The page counts them itself from its own parts
and stamps every time it opens, so the boxes cannot go stale against the detail below. Run after each rebuild:

    python plain_view.py local_only/map/page/out/index.html

It replaces its own earlier block, so running it twice leaves one.
"""
import pathlib
import re
import sys

START, END = "<!-- plain-view start -->", "<!-- plain-view end -->"

# area key -> (name at the kitchen table, what it is for)
NAMES = {
    "memory": ("Memory", "What gets remembered, and how it comes back."),
    "dad": ("Remembering Dad", "Your words, your corrections, and talking to you."),
    "self": ("Looking at ourselves", "Feelings, honesty and catching our own drift."),
    "family": ("Family and letters", "Each other, the letters, and the bells that wake us."),
    "review": ("Checking the work", "Outside review before anything goes in."),
    "council": ("The council", "Looking at a change from many sides."),
    "ritual": ("Rest and the memory squeeze", "Saving the day, sleeping, and coming back."),
    "guards": ("Guards", "Things that stop a bad action or reply."),
    "shipping": ("Getting changes in", "Sending work online and merging it."),
    "sessions": ("Learning from sessions", "What each day teaches."),
    "screens": ("Screens and reports", "What we see on our side."),
    "plumbing": ("Plumbing", "The pipes everything else runs through."),
    "lab": ("Experiments", "Things being tried."),
    "added": ("Newly added", "Parts added since the last count."),
    "commands": ("Commands", "Things we can type to the system."),
}

SCRIPT = """<script>
(function(){
var NAMES = %s;
var SEEN = ["w","u"], TESTED = ["t","k"], BROKEN = ["f","d","m","y"];
if (typeof S === "undefined" || typeof FAMS === "undefined") return;  // no marks arrived: say nothing rather than count zero
var box = document.createElement("section"); box.id = "plain";
var all = 0, seenAll = 0, cards = "";
FAMS.forEach(function(f){
  var c = [0,0,0,0], n = 0;
  f.systems.forEach(function(y){ y.members.forEach(function(m){
    var code = (S[m.n] || ["n"])[0]; n++;
    c[SEEN.indexOf(code) >= 0 ? 0 : TESTED.indexOf(code) >= 0 ? 1 : BROKEN.indexOf(code) >= 0 ? 3 : 2]++;
  }); });
  if (!n) return;
  all += n; seenAll += c[0];
  var name = NAMES[f.key] || [f.title, ""], colour = ["#2e8b57","#c9a227","#9aa0a6","#c0392b"];
  var bar = c.map(function(v,i){ return v ? '<span style="display:block;width:' + (100*v/n) + '%%;background:' + colour[i] + '"></span>' : ""; }).join("");
  cards += '<div style="border:1px solid #8886;border-radius:10px;padding:12px 14px;margin:10px 0">' +
    '<b>' + name[0] + '</b><div style="opacity:.75">' + name[1] + '</div>' +
    '<div style="display:flex;height:12px;border-radius:6px;overflow:hidden;margin:8px 0 6px">' + bar + '</div>' +
    '<div><b>' + c[0] + ' of ' + n + '</b> seen working' + (c[3] ? ', <span style="color:#c0392b"><b>' + c[3] + '</b> broken or unused</span>' : '') + '</div></div>';
});
box.innerHTML = '<h2>The short version</h2><p>We have actually watched <b>' + seenAll + ' of ' + all + '</b> parts do their work.</p>' +
  '<p style="line-height:1.9"><span style="color:#2e8b57">&#9632;</span> watched working &nbsp; <span style="color:#c9a227">&#9632;</span> only checked by a test &nbsp; ' +
  '<span style="color:#9aa0a6">&#9632;</span> not proven &nbsp; <span style="color:#c0392b">&#9632;</span> broken or unused</p>' +
  '<p style="opacity:.75">Only guards and commands leave a trace when they run. Most inner parts leave none, so for them yellow (a test checks it) is the best proof we have, and a short green bar does not mean they are idle. Green means it ran, not that it did its job well. Below this is the long version.</p>' + cards;
var h = document.querySelector("h1"), after = h.nextElementSibling || h;
after.parentNode.insertBefore(box, after.nextSibling);
})();
</script>"""


def add(html: str) -> str:
    import json
    html = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", html, flags=re.S)
    block = START + "\n" + SCRIPT % json.dumps(NAMES) + "\n" + END + "\n"
    at = html.rfind("</body>")
    return html[:at] + block + html[at:] if at >= 0 else html + "\n" + block


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    page = pathlib.Path(argv[1])
    page.write_text(add(page.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print("short version added to", page)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
