# Big Answer Buttons for Anki

An Anki desktop add-on that replaces the small Again / Hard / Good / Easy buttons with four big, colour-filled keys in the empty space of the review screen, a bit like Quizlet.

![Big answer buttons in the Anki reviewer](docs/screenshot.png)

- Each key shows its label, the next interval, and its keyboard shortcut (1–4) in the corner.
- **Show answer** gets a matching wide key with your due counts.
- Keys press down when clicked. Keyboard shortcuts keep working as normal.
- Anki's own small buttons in the bottom bar are hidden; **Edit** and **More** stay.
- Long answers scroll above the keys instead of hiding under them.
- Works in light and dark mode, and shrinks to fit narrow windows.

## Install

1. Download [`Big_Answer_Buttons.ankiaddon`](Big_Answer_Buttons.ankiaddon) from this repo (click it, then the download button). Or zip `__init__.py` and `manifest.json` yourself and rename the zip to `.ankiaddon`.
2. In Anki: **Tools › Add-ons › Install from file…** and choose the file.
3. Restart Anki.

Disable any other add-on that restyles the answer buttons (for example "The KING of Button Add-ons"), or the two will clash.

To remove it: **Tools › Add-ons**, select it, then **Disable** or **Delete**.

## How it works

The add-on uses Anki's `gui_hooks`:

- `webview_will_set_content` adds the key styles to the card view and hides the bottom-bar buttons.
- `reviewer_did_show_question` / `reviewer_did_show_answer` draw the keys into the card view. Clicking a key sends the same `ans` / `easeN` command Anki's own buttons send.

Desktop Anki only. AnkiDroid and AnkiMobile don't support add-ons.

## Licence

MIT
