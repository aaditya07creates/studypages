# StudyPages

Type in any topic and get a full, scrollable, visual study page back — headings, callouts,
tables, charts, timelines, quizzes, code blocks and embedded videos. Not a wall of chat
text, an actual lesson you can save and reopen.

A Windows desktop app built with CustomTkinter.

Full write-up: [StudyPages](https://aaditya07creates.github.io/2026-05-10-StudyPages/)

## How it works

```
you type a topic
      ↓
background thread → Cloudflare Worker → Gemini
      ↓
{"blocks": [ {...}, {...} ]}     ← structured JSON, not prose
      ↓
each block dispatched to its own renderer → a styled card
      ↓
save to disk as JSON, reopen any time
```

The key idea: **the AI doesn't write the page, it writes a structured description of the
page, and the app decides how it looks.**

## The block system

Every block has a `type` and type-specific fields, and each type maps to one render
function in a single registry:

```python
BLOCK_RENDERERS = {
    'paragraph': render_text,
    'keypoints': render_keypoints,
    'example':   render_example,
    'mcq':       render_mcq,
    'callout':   render_callout,
    'timeline':  render_timeline,
    ...
}
```

Adding a new card type is three steps: write a `render_*` function, register it here, and
describe it in the system prompt so the model knows it's allowed to emit it. Unknown types
fall back to a paragraph, so a weird response degrades instead of breaking the screen.

**Supported blocks:** `heading`, `subheading`, `paragraph`, `keypoints`, `callout`
(info/warning/success/tip), `quote`, `summary`, `table`, `chart` (bar/line/pie),
`timeline`, `comparison`, `mcq`, `example`, `code`, `link`, `youtube`.

## LLM output is messy

Models rarely return clean JSON. They wrap it in explanation, code fences, a `<reasoning>`
block, or a friendly sentence. So the client runs a gauntlet: strip the reasoning block,
unwrap fences, then scan for the first **balanced** `{...}` object by counting braces —
rather than naively grabbing from the first `{` to the last `}`, which breaks the moment a
brace shows up in prose.

Ask for structure, then parse defensively like you're reading input from a stranger.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env      # then fill in your own values
python __main__.py
```

`.env`:

```env
STUDYPAGES_WORKER_URL=https://your-worker.workers.dev/
STUDYPAGES_SECRET_KEY=your_shared_secret_here
```

The app talks to a Cloudflare Worker that proxies to Gemini, so the model API key lives on
the Worker and never ships inside the app. You'll need to deploy your own Worker and point
`STUDYPAGES_WORKER_URL` at it.

Lessons are saved to `C:\StudyPages\Lessons`.

## Try it without an API key

`lessons/` has pre-generated sample lessons (solar system, photosynthesis, blockchain,
stocks). Open them via **Saved Lessons** to see what the renderers produce.

## Status

Work in progress, and honest about it:

- The code still says **GraspMaster** in places (classes, comments) — the rename is mid-flight
- `COLORS_DARK` exists but **dark mode isn't wired up**
- The system prompt claims LaTeX support, but **there's no LaTeX rendering** — math shows as raw text
- `render_image` is currently a no-op
- Paths are hard-coded to Windows

## File map

| File | Role |
|---|---|
| `__main__.py` / `app.py` | Entry points (`app.py` adds a splash screen + single-instance lock) |
| `ui.py` | Top-level controller, swaps between front page and study page |
| `front_page.py` | Topic input, loading animation, background generation thread |
| `study_page.py` | Renders a lesson, scroll system, progress bar |
| `block_renderers.py` | Every `render_*` function + the `BLOCK_RENDERERS` registry |
| `gemini_client.py` | Backend call, system prompt, robust JSON extraction |
| `storage.py` / `dialogs.py` | Save/load lessons, browse saved lessons |
| `ui_constants.py` | `COLORS`, `FONTS`, `ANIMATION`, `LAYOUT` config |
