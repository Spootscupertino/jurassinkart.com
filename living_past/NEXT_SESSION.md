# The Living Past — Next Session Launch Prompt (updated 2026-09-23)

> Paste the block under **The prompt** into a fresh session.

---

## The prompt

Vol V, The Living Past. **32 of 32 organisms have a cutout and a place; the poster is bare bones and now needs to be
made meticulous.** Read *Where we are* below, then `PLATE_ASSEMBLY.md`. Serve the poster (`.claude/launch.json` →
`living-past-static`, port 4599) and open **`poster_mockup_live.html?only=1&blend=1`** (the Photoshop-blended scene;
drop `blend=1` for the plain code composite; **press N** to hide the callout numerals).

**Eric's verdict, 2026-09-23:** *"we have the bare bones but now we are at the point to be meticulous, because this is
what will make the poster visually compelling. Each group needs to be its own balanced scene."* And: *"realistically
we are going to have to re-do some animals in MJ to make them feel like they are part of the scene."* Earlier the same
day: animals were "a 2/10 — jumbled together, no reality feel", "all the animals need to be bigger", "the animals
around the rex need to shine like him". The T. rex is the quality bar. Everything else is measured against him.

**Work the way that works.** Eric fires MJ; Claude loads the prompt into the box (`form_input`), reads the grid in the
in-app browser, argues the pick, downloads through **Claude in Chrome** (`fetch(cdn.midjourney.com/<job>/0_<i>.png)`),
measures margin on the RAW plate (`tools/_rawmargin.py`), knocks out with `tools/ps_isolate.py`, places, **shows the
result as an image every time** (crop + step-back), and commits. One thing at a time. Do not print.

**The unit of work is now the SCENE, not the organism.** Each scene is its own scale world (`GROUP_MUL` in
`tools/place_on_backdrop.py`): sizes are true *within* a scene and the scene is scaled to read. Take them one at a time,
finish one before starting the next:

1. **The land tableau** (rex, Edmontosaurus, Triceratops, Ankylosaurus, Pachycephalosaurus, Ornithomimus, Dakotaraptor,
   Palaeosaniwa) — first, because it is the hero and the most broken.
2. **The sea** (Mosasaurus, Prognathodon, Crow shark, Xiphactinus, Enchodus, Baculites, belemnite, Inoceramus, crinoid).
3. **The three windows** — log (bugs, 150x), river margin (10x), burrow (7.5x) — each a small diorama of its own.
4. **The sky** (Quetzalcoatlus) and the volcano corner.

For each scene: decide the *story* (who is looking at whom, who is fleeing, who is hunting), the *depth layout*, and
the *light*; **list every animal whose current cutout cannot serve that story and re-shoot it in MJ** (a new angle, a
new pose, a proper 3/4 view, a lower camera). Flip and tilt (`stage.flip`, `stage.rot`) can only rotate a pose that
already exists — they cannot change a posture.

---

## Where we are

| | state |
|---|---|
| Plate | `plates/backdrop_v11.png` — v10 + the **volcano moved into the back-left corner** (X −0.035, W .27; ash and magma windows follow) |
| Windows | **six** glass windows: log, burrow, river margin, shell, ash, magma |
| Cast | **32 of 32** placed (`plates/organisms/CR##_*_isolated.png`, staging in `volume_v.json`) |
| Scene image | `plates/_scene_cast.png` = `_scene_live.png` (code composite); `plates/_blend_v3_flat.png` (Photoshop-blended) |
| Layered PSD | `plates/LivingPast_VolV_layers.psd` — backdrop, ground shadows, 32 organism layers each with its own rim/dust/caustics/bubbles, hidden reference (not in git; regenerate) |
| Annotation layer | 32 circled brass numerals + a "Sense of scale" key (17 m Mosasaurus beside a 1.8 m person) + a Law #2 key naming every magnified window |
| Encyclopedia | 32 pages, `python3 tools/build_organism_pages.py` |
| Rank | Eric: rex is right; the rest ~2/10 → "better!" after scale groups, still "jumbled, no reality feel" |

### The pipeline (all committed)

- `tools/lp_organism_prompt.py CR##` → MJ prompt. `tools/lp_plate_prompt.py <slot>` → back-plate prompts.
- **Editor outpaint trick:** open the tile → **Open Editor** → drag **Scale** to ~70% → put a fill prompt in the box →
  **Submit edit**. It extends a clipped plate's margins. **After an edit, navigate back to `/imagine` before loading the next
  prompt** — filling the box on an `/edit/` page re-runs the edit on the old image (cost us a wasted grid).
- `tools/_cast.sh` re-places everything; `tools/export_psd.sh` writes the layered PSD (**it closes Photoshop's open docs
  first** — rewriting an open PSD raises a modal "disk copy changed" dialog that silently blocks every later script) and
  `annotations.json`; `tools/enviro_layers.py` makes the shadow/rim/dust/caustics/bubbles layers;
  `tools/ps_blend_pass.jsx` is the Photoshop grade (**always reopens the untouched layered file, so passes never stack**).
  Run it detached: `osascript -e 'with timeout of 900 seconds … do javascript file …'`, then poll for the flat PNG.
- Per-organism `stage` keys in `volume_v.json`: `x`, `y`, `plane`, `mul` (perspective — follows the ground line),
  `spanM` (visible width in metres, for 3/4 or curled plates), `flip`, `rot`, `pose`.

### Traps learned this session

- **Isolated cutouts are pre-trimmed**, so their bbox always touches the edges. Measure clipping on the RAW plate.
- **A 3/4-view plate is not its own length.** Size it by `spanM`, never by the roster length (a 3/4 Ankylosaurus was 5 m tall).
- **A lined-up herd reads as jumbled.** Scale must follow where an animal stands: `mul = f(y)` (far .30 @ y .452 → fg 1.0 @ y .64).
- **The `shelf` plane's y (.30) is the sea SURFACE line**, so every shelf animal takes an explicit `stage.y`.
- **Shadows lie on the ground**: they must be ordered *below every animal* in the PSD, or the rex's shadow multiplies across
  the animal in front of it. Shear > ~1.2 turns them into black streaks.
- **Big animals need big, slow caustics**, or a Mosasaurus gets a scale-pattern net.
- **MJ ignores "central 60% of the frame"** and `--no spikes`; describe what you want positively, fix framing with the editor.
- **`ps_isolate` drops soft material** (the nest lost its soil; hyphae are translucent). Photoshop should Screen the hyphae.
- **The scene box crops ~4.7% off each side** (`object-fit: cover`, plate is wider than the box). Decide: rebuild the box or accept.

---

## Where we need to work — the honest list

**Why it still doesn't feel real (Eric's read, and mine):**

1. **No foreground.** Nothing passes in front of any animal's feet — no tufts, rocks, ferns, dust. Every animal is a sticker
   on the ground plane. This is the single biggest tell.
2. **The poses don't belong to the scene.** Every cutout is one MJ studio pose shot on grey. Flip/tilt cannot make the
   Triceratops charge, the Edmontosaurus look back, the raptor leap. **Re-shoot in MJ**, and shoot *for the story*.
3. **Lighting is mixed.** MJ rendered each animal under its own studio light. The scene has a low sunset key from the
   upper right. Re-shoots should carry that light in the prompt (warm rim, cool fill), or Photoshop has to fake it.
4. **The plain is a flat gradient** with no rocks, bushes or ferns at animal scale to interact with.
5. **The small animals are flat and undersized** (Pachycephalosaurus, Ornithomimus, Ankylosaurus).
6. **The windows** are a plate with animals pasted on top — no contact shadow on the window's surface, and the animals are
   lit by studio light, not the window's glow.
7. **Sea:** the Inoceramus/crinoid still read as objects on black; the shelf fish are floating cutouts with no interaction.
8. **The nest** lost its soil bowl and has 6–8 eggs, not 7. The hyphae need Screen. The Prognathodon head is longer than its
   dossier ("short, deep, blunt").

**Content debts:** CR09's age range disagrees (roster [69,66] vs research [72,66]) and feeds `roster_audit.py`'s Law #1;
CR03's shaggy feathers vs its `well_documented` badge; seven records describe their own placement in prose (CR01/CR16 now
wrong) — generate that sentence from `stage`. CR23's page has an "editorial hold".

**Not started (Eric: "dial in the poster before worrying about backend QR and website stuff"):** the QR field-guide app with
image recognition. Decisions already made: ONE master QR (per-entry QRs are gone); every organism keeps a canonical cutout
and a placed bounding box in `annotations.json` — that is the recognition set and the tap map.

**Housekeeping:** ~25 commits on `main`, **not pushed** (origin dual-pushes to both remotes; LFS objects need a separate sync
to the dev mirror — `tools/end_session_daddy.sh` refuses to run on main). `printify/` still has two unrelated uncommitted
edits; `.agents/`, `.codex/`, `AGENTS.md` are untracked config from another agent runtime.

_(Earlier launch prompts: `SESSION_2026-07-10.md`, `SESSION_2026-07-23.md`.)_
