# Homepage DOM captures

Inputs for `tools/build-static-homepage.py`. They are committed on purpose:
the homepage React SOURCE DOES NOT EXIST in this repo (`dist/` is a built
payload), so these two files are the only way to re-run the build. The
previous copies lived in a session scratchpad, which is exactly how this
project once ended up with a CLAUDE.md pointing at a deploy script that no
longer existed.

| file | what it is |
|---|---|
| `home-root-20261201.html` | `#root` innerHTML of the live React homepage, chat CLOSED, captured 1 Dec 2026 |
| `home-chat-panel-20261201.html` | just the chat panel, lifted from a second capture taken with the chat OPEN |

Two captures, not one, and the builder refuses to mix them up. React removes
the chat toggle button while the panel is open, and by the time a chat-open
capture can be taken the welcome popup (`fab-popup.js`, not React) has fired
on its own timer - so that capture has 3 forms, a popup baked into the
markup and no chat button. The base is the CLOSED page; only the panel is
lifted across.

Re-capture with `scratchpad/static-home/capture_server.py`: the browser
POSTs its own `document` back to disk, because 300 KB of DOM should not
travel through an agent's context.

Rebuild:

    python -I tools/build-static-homepage.py \
      --capture tools/captures/home-root-20261201.html \
      --chat-panel tools/captures/home-chat-panel-20261201.html
    # add --apply to write dist/index.html

## The builder runs ONCE, against the React index.html

`build-static-homepage.py` reads `dist/index.html` to splice into, and dies
with *"the React bundle &lt;script&gt; was not found in &lt;head&gt;"* if that file
is already the static page - which it is, from 2 Dec 2026. To rebuild, get
the React homepage out of git first:

    git show 8a53e5c:dist/index.html > /tmp/react-index.html   # last React one

Then run the two steps, in this order:

    python -I tools/build-static-homepage.py --capture ... --chat-panel ... --apply
    python -I tools/build-nav.py --apply

**The second step is required, not tidying.** The builder copies the nav bar
off a donor page (`/about`), which carries its own section state - so the
copy marks the homepage as sitting inside the Services menu.
`build-nav.py` builds the bar for the page it is writing and gets that
right. Measured 2 Dec 2026, the two differ by exactly that one attribute.
