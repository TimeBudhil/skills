---
name: wireframe
description: Build a low-fidelity wireframe of the flows the user lists - greyscale boxes, labels and links between screens, no colour, font or image styling - in Figma when any Figma MCP tool is available, else as HTML in a gitignored prototypes/<slug>/ folder at the project root. Leaves one HISTORY line with the link or folder and the flows it settled, then offers to-flows and grill-requirements. Optional; no skill requires it. Use when the user runs /wireframe, or wants to sketch, wireframe, mock up or click through screens or flows cheaply before styling them.
---

# Wireframe

A wireframe is **a throwaway, clickable sketch of screens and the links between them**, built to find and refine flows, for fewer tokens than prototype. It answers "which screens, in what order, reached how?", never "what should it look like?" (that is prototype's UI branch). It is optional: no skill requires a wireframe run, and front-end work can start without one (D29, R17.3).

## The docs you read and write

- **Formats:** `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` owns the HISTORY entry shape (§ HISTORY entries), the offer protocol (§ Offer protocol) and the free-text rule (§ Free-text answers). If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin root is the folder two levels above this SKILL.md.
- **Vocabulary:** `docs/GLOSSARY.md`, if it exists, so screen names and labels use the project's terms.
- **Context:** `docs/flows/INDEX.md`, if it exists, for flows already written; grep `docs/REQUIREMENTS.md` for the R and D ids the listed flows touch (never read it whole).
- **Writes:** wireframe files only (in Figma, or inside `prototypes/<slug>/`), `.gitignore`, then exactly one HISTORY entry. Nothing else in `docs/`: no D-id, no flow file, no VISUAL-IDENTITY (a wireframe picks no look).

## Rules

1. **Low fidelity, no styling.** Each screen is greyscale boxes with plain text labels naming what goes there ("Task list", "Save button"), and links to the screens it leads to. No colour (greys, black and white only), no font styling (no font family, size, weight or web fonts), no images (no `<img>`, icons, SVG, `background-image` or `url(...)`). In HTML, CSS is layout only: `display`, `grid`/`flex`, `width`, `margin`, `padding`, `border`, plus a grey `background` where a box needs a fill.
2. **Cheap.** One screen per step of the listed flows and nothing else: no variants, no real copy, no state, no JavaScript. In HTML, one `index.html` holds every screen as a `<section id="<screen>">`, and each link is an `<a href="#<screen>">`. Spend fewer tokens than prototype would.
3. **Figma first, HTML otherwise** (D29). If any Figma MCP tool is available in this session (a tool whose name contains `figma`, any case), build the wireframe in Figma: one frame per screen, grey rectangles and text labels, prototype links between frames; the record is the file's link. If none is available, write HTML to `prototypes/<slug>/` at the project root (D32); the record is that folder. No Figma tools is never a failure.
4. **Kept out of git.** The prototypes folder is listed in `.gitignore`, so `git status` never shows wireframe files. Never edit a tracked file to host a wireframe.

## Process

### 1. Take the flows

List the flows the user named, each as a short name and its screens in order. Ask only what's missing, one question at a time (with `AskUserQuestion` if it's available); if the user answers with `/huh`, `/wait-what` or `?`, follow CONVENTIONS § Free-text answers. Pick a short kebab-case `<slug>` for the run.

Done when every flow has a name and an ordered list of screens.

### 2. Pick the medium

Check the session's tools for any Figma MCP tool (rule 3). Say which medium you'll use and why in one line.

Done when the medium is Figma (a tool was found) or HTML (none was).

### 3. Build it

- **Figma:** create one frame per screen with greyscale rectangles and labels, and link the frames along each flow (rule 1). Note the file's link.
- **HTML:** create `prototypes/<slug>/` at the project root; add `prototypes/` to `.gitignore` if no line covers it (create `.gitignore` if missing). Write `prototypes/<slug>/index.html` by rules 1 and 2: a plain list of links to each flow's first screen at the top, then every screen.

Done when every screen of every listed flow exists and links to the next one; for HTML, `git check-ignore -q prototypes/<slug>` succeeds, `git status --porcelain` lists nothing under `prototypes/`, `grep -nEi 'font|<img|<svg|url\(' prototypes/<slug>/index.html` finds nothing, and every colour in the CSS (`<style>` and `style=""`, not `href="#..."` anchors) is a grey (equal channels).

### 4. Hand it over

Give the user the Figma link or the path to `index.html` (opened by double-click). Iterate on their feedback: move, add or cut screens and links, keeping rules 1 and 2.

Done when the user says which flows it settled (a flow whose screens and order they accept), or that it settled none.

### 5. Record it

Append exactly one HISTORY entry, without reading the file, in the shape `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` § HISTORY entries sets: headed `## YYYY-MM-DD: Wireframe <slug> (no IDs)`, with one line naming the Figma link or the `prototypes/<slug>/` folder and the flows it settled (or "settled none" and what it showed). Change nothing else in `docs/`.

Done when `git diff --stat -- docs/` shows only `docs/HISTORY.md`, and it gained exactly one `## ` heading naming the link or folder.

### 6. Offer the next skills

Ask one question per offer, with the recommended answer first:

- **Offer to-flows** when the run settled a flow (D38, R21.5): "write the settled flow(s) as flow files with to-flows?" On a yes, run to-flows with the Figma link or the `prototypes/<slug>/` folder and the settled flows as its input, one flow per run. Skip this offer when nothing was settled.
- **Offer grill-requirements** (R17.2): "update the requirements from what the wireframe showed?" On a yes, run grill-requirements in update mode, with the HISTORY line as the starting point.

Done when each offer that applies was asked and, on a yes, its skill has run.

### 7. Offer JUMPPOINT

Follow the offer protocol in `${CLAUDE_PLUGIN_ROOT}/templates/CONVENTIONS.md` (§ Offer protocol): ask whether to update JUMPPOINT now, and only on a yes run update-jumppoint in a subagent. Skip it if a skill run in step 6 already made the offer. Never write `docs/JUMPPOINT.md` yourself.

Done when the offer was made (here or by a step 6 skill) and, on a yes, update-jumppoint has run.
