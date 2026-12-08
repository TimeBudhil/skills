# UI Prototype

Generate **several radically different UI variations** on a single throwaway route, switchable from a floating bottom bar. The user flips between variants in the browser, picks one (or steals bits from each), then the rest stay behind in the ignored prototypes folder.

If the question is about logic/state rather than what something looks like, this is the wrong branch. Use [LOGIC.md](LOGIC.md).

## Where it lives

Everything goes in its own `prototypes/<slug>/` folder **inside the app** (next to the pages it is for, wherever the app's source lives), and the variants are reached through a **throwaway route** following whatever routing convention the project already uses. Name the route so it's obviously a prototype (include the word `prototype` in the path or filename). If the router needs the route file outside the prototypes folder, keep that file to a one-line mount of the folder's switcher and add its path to `.gitignore` too. No tracked file is edited.

## When this is the right shape

- "What should this page look like?"
- "I want to see a few options for this dashboard before committing."
- "Try a different layout for the settings screen."
- Any time the user would otherwise spend a day picking between three vague mockups in their head.

## Two sub-shapes: strongly prefer sub-shape A

A UI prototype is much easier to judge when it's **butting up against the rest of the app**: real header, real sidebar, real data, real density. A route on its own is a vacuum: every variant looks fine in isolation. Default to sub-shape A whenever there's a plausible existing page to host the variants. Only reach for sub-shape B if the prototype genuinely has no nearby home.

### Sub-shape A: adjustment to an existing page (preferred)

The page already exists. The throwaway route renders that page's real layout and reuses its data fetching, params and auth by importing them, and swaps only the part being prototyped, gated by a `?variant=` URL search param. The existing page itself is not edited.

If the prototype is for something that doesn't yet have a page but *would naturally live inside one* (a new section of the dashboard, a new card on the settings screen, a new step in an existing flow), it's still sub-shape A. Mount the variants inside the host page's layout on the throwaway route.

### Sub-shape B: a new page (last resort)

Only use this when the thing being prototyped genuinely has no existing page to live inside (e.g. an entirely new top-level surface, or a flow that can't be embedded anywhere sensible). The throwaway route then stands alone. Same `?variant=` pattern.

Before committing to sub-shape B, sanity-check: is there really no existing page whose layout this could be embedded in? An empty route hides design problems that a populated one would expose.

In both sub-shapes the floating bottom bar is identical.

## Process

### 1. State the question and pick N

Default to **3 variants**. More than 5 stops being radically different and starts being noise, so cap there.

Write down the plan in one line, at the top of the switcher file in `prototypes/<slug>/`:

> "Three variants of the settings page, switchable via `?variant=`, on the throwaway `/prototype/settings` route."

This works whether the user is here to push back or not.

Done when the one-line plan, with N between 1 and 5, heads the switcher file.

### 2. Generate radically different variants

Draft each variant, one file each in `prototypes/<slug>/`. Hold each one to:

- The page's purpose and the data it has access to.
- The project's component library / styling system (TailwindCSS, shadcn, MUI, plain CSS, whatever).
- A clear exported component name, e.g. `VariantA`, `VariantB`, `VariantC`.

Variants must be **structurally different**: different layout, different information hierarchy, different primary affordance, not just different colours. Three slightly-tweaked card grids isn't a UI prototype, it's wallpaper. If two drafts come out too similar, redo one with explicit "do not use a card grid" guidance.

Done when each of the N variants is its own file in `prototypes/<slug>/`, and no two share a layout.

### 3. Wire them together

Create a single switcher component in `prototypes/<slug>/`, mounted by the throwaway route:

```tsx
// pseudo-code, adapt to the project's framework
const variant = searchParams.get('variant') ?? 'A';
return (
  <>
    {variant === 'A' && <VariantA {...data} />}
    {variant === 'B' && <VariantB {...data} />}
    {variant === 'C' && <VariantC {...data} />}
    <PrototypeSwitcher variants={['A','B','C']} current={variant} />
  </>
);
```

For sub-shape A: the existing page's data fetching runs above the switcher (imported, not copied into the page); only the rendered subtree changes per variant.

For sub-shape B: the throwaway route mounts the same switcher on its own.

Done when the throwaway route renders each variant by its `?variant=` key.

### 4. Build the floating switcher

A small fixed-position bar at the bottom-centre of the screen with three pieces:

- **Left arrow**: cycles to the previous variant (wraps around).
- **Variant label**: shows the current variant key and, if the variant exports a name, that name too. e.g. `B (Sidebar layout)`.
- **Right arrow**: cycles forward (wraps around).

Behaviour:

- Clicking an arrow updates the URL search param (use the framework's router, e.g. `router.replace` on Next, `navigate` on React Router, etc) so the variant is shareable and reload-stable.
- Keyboard: `←` and `→` arrow keys also cycle. Don't intercept arrow keys when an `<input>`, `<textarea>`, or `[contenteditable]` is focused.
- Visually distinct from the page (e.g. high-contrast pill, subtle shadow) so it's obviously not part of the design being evaluated.
- Hidden in production builds: gate on `process.env.NODE_ENV !== 'production'` or an equivalent check, as a second guard behind `.gitignore`.

Put the switcher in `prototypes/<slug>/` with the variants, so the whole prototype is one ignored folder.

Done when the arrows and the `←`/`→` keys cycle the variants through the URL, and the bar is hidden in production builds.

### 5. Hand it over

Surface the URL (and the `?variant=` keys). The user will flip through whenever they get to it. The interesting feedback is usually **"I want the header from B with the sidebar from C"**, which is the actual design they want.

Done when the user has the URL and the variant keys.

### 6. Record the verdict

Once a variant has won, record the verdict (which variant and why) the way the [SKILL](SKILL.md) step 5 describes. When the winner is folded into the real code, rewrite it properly there:

- **Sub-shape A**: build the winning design into the existing page.
- **Sub-shape B**: build the winning variant as a real route.

The full set of variants and the switcher stay in the ignored `prototypes/<slug>/` folder as the primary source; nothing from it is committed, since variant components and the switcher left in tracked code rot fast and confuse the next reader.

Done when the verdict is recorded as the SKILL's step 5 describes.

### 7. Offer VISUAL-IDENTITY

Once the pick is recorded, offer to write or update `docs/VISUAL-IDENTITY.md` from the picked variant, the way the [SKILL](SKILL.md) step 6 describes: one question, and only on a yes the doc is written from its template, at most 60 lines. The doc is optional; on no, nothing is written.

Done when the user answered and, on a yes, `docs/VISUAL-IDENTITY.md` matches its template in at most 60 lines.

## Anti-patterns

- **Variants that differ only in colour or copy.** That's a tweak, not a prototype. Real variants disagree about structure.
- **Sharing too much code between variants.** A shared `<Header>` is fine; a shared `<Layout>` defeats the point. Each variant should be free to throw out the layout.
- **Wiring variants to real mutations.** Read-only prototypes are fine. If a variant needs to mutate, point it at a stub: the question is "what should this look like", not "does the backend work".
- **Promoting the prototype directly to production.** The variant code was written under prototype constraints (no tests, minimal error handling). Rewrite it properly when you fold it in.
- **Editing a tracked page to host the variants.** It puts prototype code in `git status`. Import from the page instead.
