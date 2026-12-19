# Big Answer Buttons
# Four big "keycap" answer buttons in the empty card area, above Edit / More.
# Each key shows its keyboard shortcut (1-4 / Space), its label and the next interval.
# To undo: Tools > Add-ons > select this > Disable.

import json

from aqt import gui_hooks, mw
from aqt.reviewer import Reviewer, ReviewerBottomBar

CARD_CSS = """
<style id="bab-style">
:root {
  --bab-again: #e5484d; --bab-again-skirt: #a8262b;
  --bab-hard:  #f59f00; --bab-hard-skirt:  #b06a00;
  --bab-good:  #2f9e57; --bab-good-skirt:  #1c6b39;
  --bab-easy:  #3b7cf6; --bab-easy-skirt:  #2353b3;
  --bab-neutral: #e6e9ee; --bab-neutral-skirt: #b9c0ca; --bab-neutral-ink: #1d232b;
  --bab-key-h: 150px;
}
.nightMode {
  --bab-neutral: #3a4049; --bab-neutral-skirt: #20242a; --bab-neutral-ink: #f2f4f7;
}
body { padding-bottom: calc(var(--bab-key-h) + 70px) !important; }

#bab-panel {
  position: fixed; left: 0; right: 0; bottom: 0; z-index: 9999;
  display: flex; justify-content: center;
  padding: 0 32px 34px;
  pointer-events: none;
}
#bab-panel[hidden] { display: none; }
#bab-row {
  pointer-events: auto;
  width: 100%; max-width: 1240px;
  display: grid; grid-auto-flow: column; grid-auto-columns: 1fr; gap: 18px;
}
.bab-key {
  position: relative; box-sizing: border-box;
  height: var(--bab-key-h); border: 0; border-radius: 22px;
  font-family: ui-rounded, "SF Pro Rounded", -apple-system, system-ui, sans-serif;
  color: #fff; cursor: pointer;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
  box-shadow: 0 8px 0 var(--skirt), 0 14px 24px rgba(0,0,0,.28);
  transform: translateY(0);
  transition: transform 70ms ease-out, box-shadow 70ms ease-out, filter 120ms;
  -webkit-user-select: none; user-select: none;
}
.bab-key:hover { filter: brightness(1.07); }
.bab-key:active, .bab-key.bab-pressed {
  transform: translateY(6px);
  box-shadow: 0 2px 0 var(--skirt), 0 4px 10px rgba(0,0,0,.25);
}
.bab-label { font-size: 38px; font-weight: 700; letter-spacing: -0.01em; line-height: 1; }
.bab-ivl   { font-size: 19px; font-weight: 500; opacity: .88; line-height: 1; }
.bab-hint {
  position: absolute; top: 12px; left: 16px;
  font-size: 15px; font-weight: 600; opacity: .6;
}
.bab-key[data-ease="1"] { background: var(--bab-again); --skirt: var(--bab-again-skirt); }
.bab-key[data-ease="2"] { background: var(--bab-hard);  --skirt: var(--bab-hard-skirt); }
.bab-key[data-ease="3"] { background: var(--bab-good);  --skirt: var(--bab-good-skirt); }
.bab-key[data-ease="4"] { background: var(--bab-easy);  --skirt: var(--bab-easy-skirt); }
.bab-key.bab-show {
  background: var(--bab-neutral); --skirt: var(--bab-neutral-skirt); color: var(--bab-neutral-ink);
}
.bab-key.bab-show .bab-ivl { font-variant-numeric: tabular-nums; }

@media (max-width: 700px) {
  :root { --bab-key-h: 104px; }
  #bab-panel { padding: 0 12px 18px; }
  #bab-row { gap: 10px; }
  .bab-label { font-size: 26px; }
  .bab-ivl { font-size: 15px; }
}
@media (prefers-reduced-motion: reduce) {
  .bab-key { transition: none; }
}
</style>
<script>
function babRender(html) {
  var p = document.getElementById("bab-panel");
  if (!p) {
    p = document.createElement("div");
    p.id = "bab-panel";
    document.body.appendChild(p);
  }
  p.innerHTML = '<div id="bab-row">' + html + '</div>';
  p.hidden = false;
}
function babPress(cmd, el) {
  if (el) { el.classList.add("bab-pressed"); }
  pycmd(cmd);
}
</script>
"""

# Hide Anki's own small buttons in the bottom bar; keep Edit and More.
BOTTOM_CSS = """
<style id="bab-bottom">
#middle button[data-ease], #middle .nobold, #ansbut { display: none !important; }
</style>
"""


def _key(cmd, label, ivl, hint, extra_class="", ease=None):
    data = f' data-ease="{ease}"' if ease else ""
    return (
        f'<button class="bab-key {extra_class}"{data} tabindex="-1" '
        f'onmousedown="event.preventDefault()" '
        f"onclick=\"babPress('{cmd}', this)\">"
        f'<span class="bab-hint">{hint}</span>'
        f'<span class="bab-label">{label}</span>'
        f'<span class="bab-ivl">{ivl}</span>'
        f"</button>"
    )


def _inject(web_content, context):
    if isinstance(context, ReviewerBottomBar):
        web_content.head += BOTTOM_CSS
    elif isinstance(context, Reviewer):
        web_content.head += CARD_CSS


def _render(reviewer, html):
    reviewer.web.eval(f"babRender({json.dumps(html)});")


def _on_question(card):
    r = mw.reviewer
    try:
        counts = r._remaining()
    except Exception:
        counts = ""
    _render(r, _key("ans", "Show answer", counts, "Space", "bab-show"))


def _on_answer(card):
    r = mw.reviewer
    # wait for any custom-scheduling changes, like Anki does for its own buttons
    if not getattr(r, "_states_mutated", True):
        mw.progress.single_shot(50, lambda: _on_answer(card))
        return
    try:
        labels = mw.col.sched.describe_next_states(r._v3.states)
    except Exception:
        labels = None
    show_times = mw.col.conf.get("estTimes", True)
    keys = []
    for ease, label in r._answerButtonList():
        ivl = labels[ease - 1] if (labels and show_times) else ""
        get_key = getattr(mw.pm, "get_answer_key", None)
        hint = (get_key(ease) if get_key else None) or str(ease)
        keys.append(_key(f"ease{ease}", label, ivl, hint, ease=ease))
    _render(r, "".join(keys))


gui_hooks.webview_will_set_content.append(_inject)
gui_hooks.reviewer_did_show_question.append(_on_question)
gui_hooks.reviewer_did_show_answer.append(_on_answer)
