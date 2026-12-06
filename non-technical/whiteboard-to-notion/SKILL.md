---
name: whiteboard-to-notion
description: Turns a photo of a whiteboard (or a screenshot of a digital whiteboard) into a clean Notion page. Writing becomes structured notes, action items and tables, and each drawing becomes an Excalidraw diagram embedded in the page as an image, with an editable .excalidraw file attached. Use when the user shares a whiteboard, flipchart or sketch photo and asks to "put this in Notion", "write up the whiteboard", "digitize these notes" or similar.
---

# Whiteboard to Notion

Turn a whiteboard photo into a Notion page. The text becomes real Notion blocks and each drawing becomes a clean Excalidraw diagram. The goal is a page someone who missed the meeting could read and act on.

## What you need

- **The image(s).** One or more whiteboard photos attached to the conversation.
- **The Notion connector.** Tools named `notion-create-pages`, `notion-create-file-upload`, `notion-fetch`, `notion-search`. If it isn't connected, ask the user to connect Notion first (Settings → Connectors) and stop.
- **Code execution** (optional but expected) to run `scripts/render_excalidraw.py`, which turns diagrams into SVG/PNG and `.excalidraw` files.
- **The Excalidraw connector** (optional). If its `create_view` tool is available, use it to show each diagram to the user inline before publishing.

## Workflow

### 1. Read the board

Look at every image carefully, zooming into regions if the photo is large. Split the board into **regions** and classify each:

| Region kind | Becomes |
|---|---|
| Heading / title | Page title or `##` heading |
| Lists, bullet notes, prose | Bulleted or numbered list, paragraphs |
| Grid / matrix / columns of items | Notion table |
| Names + tasks, "TODO", "AI:", checkboxes, arrows to initials | To-do items (`- [ ]`) under **Action items** |
| Boxes + arrows, flows, org charts, mind maps, timelines, architecture sketches, 2×2s | Excalidraw diagram |
| Doodles with no information | Skip |

Transcription rules:
- Keep the user's wording. Fix obvious spelling, but don't paraphrase or "improve" what was written.
- Mark anything you can't read as `[illegible]`, and anything you are unsure of with `(?)`. Never guess silently.
- Expand abbreviations only when the meaning is unambiguous on the board itself.
- Keep the board's grouping and order (generally top-left to bottom-right, or numbered if the board numbers things).
- Strikethroughs on the board mean "rejected/done": keep them as ~~strikethrough~~ only if they carry meaning (e.g. a rejected option), otherwise drop them.

### 2. Rebuild each drawing in Excalidraw

For each diagram region, write a JSON array of Excalidraw elements that reproduces its **structure** (nodes, connections, labels, grouping), not its exact pixel layout. Clean up crooked lines and align things on a grid.

Element format (compact form; the script fills in the rest):

```json
[
  {"type":"rectangle","id":"r1","x":60,"y":100,"width":180,"height":80,"roundness":{"type":3},"backgroundColor":"#a5d8ff","label":{"text":"Landing page","fontSize":20}},
  {"type":"diamond","id":"d1","x":320,"y":80,"width":160,"height":120,"backgroundColor":"#fff3bf","label":{"text":"Has\naccount?","fontSize":18}},
  {"type":"arrow","id":"a1","x":240,"y":140,"width":80,"height":0,"points":[[0,0],[80,0]],"endArrowhead":"arrow","label":{"text":"next","fontSize":16}},
  {"type":"text","id":"t1","x":60,"y":20,"text":"Signup flow","fontSize":28}
]
```

- Types: `rectangle`, `ellipse`, `diamond`, `text`, `arrow`, `line`, `freedraw`.
- `label` on shapes and arrows puts centered text inside. Use `\n` for line breaks.
- Arrows: `x`,`y` is the start point and `points` are offsets from it. Compute coordinates so arrows start and end on shape edges. `endArrowhead` / `startArrowhead`: `null`, `"arrow"`, `"triangle"`, `"bar"`, `"dot"`.
- `strokeStyle`: `"solid"`, `"dashed"`, `"dotted"`. Use dashed where the board used dashed lines.
- Every `id` must be unique.
- Sizing: labeled shapes at least 120×60, font size at least 16 (20+ for titles), and gaps of at least 30px between shapes.
- Colors: keep the board's marker colors when they mean something (e.g. red = risk). Otherwise use these pastel fills consistently: blue `#a5d8ff`, green `#b2f2bb`, yellow `#fff3bf`, orange `#ffd8a8`, purple `#d0bfff`, red `#ffc9c9`, teal `#c3fae8`. For colored text, use dark strokes (`#1e1e1e`, `#15803d`, `#2563eb`, `#b91c1c`).
- Don't use emoji, since they don't render in Excalidraw's font.

If the Excalidraw connector's `create_view` is available, call it with the same elements (prepend a `{"type":"cameraUpdate","width":800,"height":600,"x":0,"y":0}` sized to fit) so the user sees the diagram. Adjust it if they ask for changes.

### 3. Render the diagrams

Save each diagram's elements to a file and run the bundled script:

```bash
python3 scripts/render_excalidraw.py diagram-1.json --out out/diagram-1
```

This writes:
- `out/diagram-1.svg`, the rendered image.
- `out/diagram-1.png`, the same image at 2× (needs `cairosvg` with the cairo library, or `rsvg-convert`; try `pip install cairosvg` if missing).
- `out/diagram-1.excalidraw`, the editable source, which opens at excalidraw.com via *Open*.

Look at the rendered image before moving on. If text overflows a shape or arrows miss their targets, fix the JSON and re-render.

### 4. Upload the images to Notion

For each diagram:
1. Call `notion-create-file-upload` with `filename` set to `diagram-1.png` (or `.svg` if PNG export wasn't possible).
2. POST the file to the returned `upload_url` as multipart/form-data in the `file` field, with every header in `upload_headers`:
   ```bash
   curl -sS -X POST "$UPLOAD_URL" -H "<each upload_header>" -F "file=@out/diagram-1.png"
   ```
3. Keep the `suggested_markdown` from the response. That is the image block to paste into the page.
4. Do the same for `diagram-1.excalidraw` so the editable file is attached right under the image.

**If the upload fails** (for example, code execution can't reach Notion's upload host), don't block. Create the page with a callout where each diagram goes, saying `Diagram 1: drag diagram-1.png here`. Then give the user the PNG and `.excalidraw` files to drop in.

### 5. Create the page

Read `notion://docs/notion-flavored-markdown-spec` (via `notion-fetch`) before writing content, if you haven't this session.

Destination: if the user named a page or teamspace, find it with `notion-search` and use it as `parent`. Otherwise, create a private draft (`creation_mode: "draft"`) and tell the user they can move it.

Page layout:

```
title: <topic of the board, or "Whiteboard – <date>">

> Captured from a whiteboard photo on <date>. Unclear words are marked [illegible] or (?).

## Summary
2–4 sentences: what the board was about and what was decided.

## <Region heading from the board>
...notes / lists / tables in board order, with each diagram embedded where it sat on the board:
<suggested_markdown for diagram-1.png>
<suggested_markdown for diagram-1.excalidraw>

## Action items
- [ ] Task (owner if written on the board)

## Original photo
<the uploaded original photo, if the user is fine with including it>
```

- Leave out sections that would be empty (no action items means no Action items heading).
- Only include the original photo if the user agrees, since it may show people or other content.
- The Summary must only restate what's on the board. Don't add recommendations.

After creating it, show the page with `notion-page-view` and reply with the link. Include a short list of anything marked `[illegible]` or `(?)` so the user can fix it.

## Example

**Board:** a title "Q3 onboarding revamp", a left column listing pain points, a flow sketch "signup → verify email → ??? → first project", and "JR – draft emails by Fri", "AM – metrics dashboard" in a corner.

**Page:** the title *Q3 onboarding revamp*, a Summary, a **Pain points** bulleted list, an **Onboarding flow** section with the rendered Excalidraw flow (the `???` step drawn as a dashed box labeled "? (undecided)") and its `.excalidraw` attachment, and **Action items** with two to-dos: "Draft emails – JR (by Fri)" and "Metrics dashboard – AM".

## Notes

- Several photos of one board: merge them into one page, removing the overlap. Several different boards: ask whether the user wants one page or several.
- Very dense boards: prefer more, smaller diagrams over one huge one. One diagram per visual cluster on the board.
- Tables drawn on the board should become Notion tables, not diagrams.
- Don't invent connections or labels the board doesn't show. Unlabeled arrows stay unlabeled.
