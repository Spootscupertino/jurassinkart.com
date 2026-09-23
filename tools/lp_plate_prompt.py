#!/usr/bin/env python3
"""The Living Past — MJ prompt library for the BACK PLATE's harvested components.

Sibling of `lp_organism_prompt.py`. That one generates the 32 organism isolates; this one
generates the *stage* they stand on. Per PLATE_ASSEMBLY.md the plate is harvested, never
generated in one shot — so each component needs its own prompt, and those prompts have to live
somewhere reproducible instead of being retyped into MJ from memory every session.

Two rules govern everything here, both learned the hard way:

  **One idea per prompt.** A prompt that asks for the log AND the moss AND the mushrooms returns
  a muddle with none of them nailed. Six separate renders, blended along the front, read as a
  world; one crammed render reads as a bad illustration.

  **No organisms, ever.** MJ invents anatomically wrong creatures and we composite the real ones
  ourselves at true scale. Every prompt carries an explicit animal veto.

Each slot's key is the filename it must land as in `living_past/plates/candidates/`, so the
download step is deterministic:

    cp ~/Downloads/*<job-uuid>*_0.png living_past/plates/candidates/micro_moss_cushion.png

Usage:
    python3 tools/lp_plate_prompt.py --all           # every slot, annotated
    python3 tools/lp_plate_prompt.py --group micro   # just the micro-habitat set
    python3 tools/lp_plate_prompt.py --missing       # only slots with no candidate PNG yet
    python3 tools/lp_plate_prompt.py --fire          # bare prompts, one per line, for the firehose
    python3 tools/lp_plate_prompt.py micro_log_interior
"""
from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CAND = ROOT / "living_past/plates/candidates"

# Zone light, copied verbatim in spirit from mj_recipe.md rule 3 — "one world, one light" has to
# hold for the plate components too, or the grade pass in build_backdrop.py is trying to reconcile
# six different afternoons.
WARM = ("warm low golden sunset key light raking in from the upper right, long soft shadows, "
        "late-day amber tone")
SUBSURFACE = ("cool blue-green light falling from directly above, soft god-ray shafts, "
              "gentle particulate backscatter")

# Vetoes. MJ's habitat gravity is strong: ask for macro ground and it adds a horizon, ask for sky
# and it adds a mountain range for scale. A --no list is a far harder veto than another adjective.
NO_LIFE = "animals, dinosaurs, people, hands, faces, text, watermark, signature, border, frame"
NO_WORLD = f"{NO_LIFE}, horizon, sky, distant landscape, mountains"
NO_GROUND = f"{NO_LIFE}, ground, terrain, trees, buildings, aircraft, birds"

# Late Cretaceous (Hell Creek, 66 Ma) flora vocabulary. Named explicitly because MJ's default
# "forest floor" is a modern temperate one — maple leaves, lawn grass, pine cones — and grass in
# particular did not yet form ground cover anywhere on Earth at 66 Ma. Every micro-habitat prompt
# anchors to this list, and NO_MODERN vetoes the anachronisms on the way out: a positive adjective
# competes with MJ's prior, a --no overrides it.
FLORA = "fern, cycad, ginkgo and magnolia leaf litter with bald cypress needles"
NO_MODERN = "grass, lawn, turf, maple leaves, oak leaves, pine cones, flowers"
NO_FLOOR = f"{NO_WORLD}, {NO_MODERN}"


PLATES: dict[str, dict] = {
    # ---- the micro-habitat set (idea #1) ------------------------------------------------------
    # Six plates blended along the front of the poster. This is the session's emphasis: the
    # cm-scale organisms (ant 3px, beetle larva 8px at true scale) have nowhere legible to be
    # until the front of the plate is drawn at macro scale.
    "micro_log_interior": dict(
        group="micro", ar="3:2",
        idea="rotting log split open — the single best cavity for cm-scale organisms",
        prompt=(
            "extreme macro photograph of the inside of a rotting fallen log, the trunk split open "
            "lengthwise to reveal soft punky red-brown decayed heartwood, crumbling fibrous grain, "
            "old beetle galleries winding through the wood, pale fungal threads webbing the "
            f"cavity, damp bark shelf above, {FLORA} scattered at the base, {WARM}, "
            "shallow depth of field, natural color, photographic, nothing stylised"),
        no=NO_FLOOR),
    "micro_moss_cushion": dict(
        group="micro", ar="3:2",
        idea="moss cushion — the soft, saturated green note the front edge lacks",
        prompt=(
            "extreme macro photograph of a dense cushion of moss growing over damp dark earth and "
            "a half-buried stone, individual moss shoots sharp and separate, tiny water droplets "
            f"caught on the tips, liverwort creeping at the margin, {WARM}, shallow depth of "
            "field, deep saturated green, natural color, photographic, nothing stylised"),
        no=NO_FLOOR),
    "micro_fern_crozier": dict(
        group="micro", ar="2:3",
        idea="unfurling fern crozier — the one vertical gesture in an otherwise horizontal band",
        prompt=(
            "extreme macro photograph of a single unfurling fern crozier, the tight spiral "
            "fiddlehead rising on a fuzzy scaled stem, fine russet hairs catching the light along "
            f"its curve, blurred fern fronds behind it, {WARM} backlighting and rimming the "
            "spiral, shallow depth of field, natural color, photographic, nothing stylised"),
        no=NO_FLOOR),
    "micro_mushroom_cluster": dict(
        group="micro", ar="3:2",
        idea="mushroom cluster — the decomposers' home, and the front band's tonal relief",
        # Amended 2026-07-29 after micro_log_interior landed: the log plate is magnificent and
        # relentlessly amber, and three more like it would make the whole front band one hue. This
        # is the slot with the best claim on cool, pale and dark values — bone-white caps, wet black
        # earth, blue-grey shade — so it asks for them explicitly. The key light is unchanged; only
        # the SUBJECT's own colour is being steered, which keeps "one world, one light" intact.
        prompt=(
            "extreme macro photograph of a tight cluster of small pale bone-white and cream "
            "mushrooms erupting from the base of a rotting stump, gills visible beneath the caps, "
            "wet almost-black earth and dark sodden leaf litter around the stems, deep cool "
            "blue-grey shade under the cluster, one cap broken open, "
            f"{WARM} skimming only the tops of the caps, shallow depth "
            "of field, natural color, photographic, nothing stylised"),
        no=NO_FLOOR),
    "micro_puddle_edge": dict(
        group="micro", ar="3:2",
        idea="puddle edge — a water note at macro scale, and a mirror that adds sky without sky",
        prompt=(
            "extreme macro photograph of the muddy edge of a shallow rain puddle on a forest "
            "floor, the meniscus curving against a rim of dark silt, sunken leaves visible under "
            "the water, a faint warm reflection on the still surface, cracked drying mud beyond "
            f"the rim, {FLORA} at the margin, {WARM}, shallow depth of field, natural color, "
            "photographic, nothing stylised"),
        no=NO_FLOOR),
    # The shoreline window (2026-09-23). The `shore` plane sits on the horizon line, so the six
    # shore organisms (croc, turtle, gar, champsosaur, guitarfish, horseshoe crab) were 5-55 px
    # specks on the far flats. Eric chose a fifth window over skipping them: a magnification of the
    # river margin, so they can be drawn at hand-lens scale like the log window's insects. The plate
    # therefore has to be an EMPTY, lit, low-angle margin with open foreground for compositing —
    # water, wet sand, shell and pebble, no animals, and a clear band of bare sand in the lower half.
    "micro_shore_margin": dict(
        group="micro", ar="3:2",
        idea="river margin — the shoreline window's ground: shallow water meeting wet sand at animal eye-level",
        prompt=(
            "low-angle photograph at ground level of the shallow margin of a river mouth, a thin "
            "sheet of clear water lapping onto smooth wet tan sand, fine ripple marks in the sand, "
            "a few scattered pebbles and small bivalve shells, a soft shoreline curve crossing the "
            "frame from lower left to upper right, open bare sand across the lower half of the "
            "frame, dark silty shallows beyond, a faint warm reflection of the sunset sky on the "
            f"water, {WARM}, shallow depth of field, natural color, photographic, nothing stylised"),
        no=f"{NO_FLOOR}, tracks, footprints, seaweed, driftwood, plants"),
    # The burrow window (2026-09-23). The underground has four residents (Didelphodon, Cimolestes, a
    # seven-egg nest clutch, and the mycorrhizal network) and no room on a soil ribbon that is a few
    # dozen pixels tall. Eric: "a window with great detail zoomed in ... make it look like a burrow."
    # So the plate is a CUTAWAY: a side-on section through soil, like a museum diorama, with a smooth
    # rounded tunnel opening into a domed chamber that has a bare level floor for the animals to be
    # composited onto. Empty of life — MJ invents anatomically wrong creatures and eggs; the real
    # ones are cut in at a declared 8x.
    "micro_burrow_chamber": dict(
        group="micro", ar="3:2",
        idea="burrow cutaway — the underground window's stage: a domed chamber with a bare floor, in section",
        prompt=(
            "close-up photograph of a cutaway cross-section through dark loamy soil showing an "
            "empty underground animal burrow seen from the side like a museum diorama, a smooth "
            "rounded tunnel curving down from the upper left into a spacious domed chamber with a "
            "level bare-earth floor, finely layered soil strata above and below the chamber, pale "
            "fibrous plant roots hanging from the chamber ceiling and crossing the walls, faint "
            "white threads of fungal hyphae clinging to the roots, a few small pebbles, deep shadow "
            "in the far corners, warm low golden amber sunset light spilling in from the tunnel mouth "
            "at the upper left and raking across the chamber floor with long soft shadows, "
            "shallow depth of field, natural color, photographic, nothing stylised"),
        no=f"{NO_FLOOR}, eggs, nest, mammal, insect, worm, bones, tracks, footprints, plants above ground, leaves"),
    "micro_bark_crevice": dict(
        group="micro", ar="2:3",
        idea="bark crevice — the vertical surface habitat; everything else in the set is ground",
        prompt=(
            "extreme macro photograph of a deep vertical crevice in the thick fissured bark of an "
            "ancient conifer, ridged plates of grey-brown bark separated by a dark sheltered "
            "channel, dried resin bleeding down one ridge, lichen crusting the outer plates, "
            f"{WARM} raking across the ridges so the fissure reads deep, shallow depth of field, "
            "natural color, photographic, nothing stylised"),
        no=NO_FLOOR),

    # ---- the sky, as three stacked plates (idea #4) -------------------------------------------
    # Stop hunting for one sky that does everything. Three plates, stacked by altitude, each doing
    # one job — exactly the harvesting thesis applied to the top third of the poster.
    "sky_high_cirrus": dict(
        group="sky", ar="16:9",
        idea="top band — thin ice cloud in deep indigo; the asteroid whisper lands here",
        prompt=(
            "photograph of high altitude sky only, looking straight up into deep clear indigo, "
            "thin wispy cirrus ice clouds streaked in fine parallel filaments across the upper "
            "atmosphere, faintly lit warm from below by a sun already low out of frame, vast empty "
            "airy space, natural color, photographic, nothing stylised"),
        no=NO_GROUND),
    "sky_mid_cumulus": dict(
        group="sky", ar="16:9",
        idea="middle band — the sculpted volume that gives the sky depth",
        prompt=(
            "photograph of mid-altitude sky only, scattered cumulus clouds with sculpted sunlit "
            "tops and soft violet-grey undersides, lit from low on the right so each cloud casts "
            "its own shadow across the one behind it, clear air between them, natural color, "
            "photographic, nothing stylised"),
        no=NO_GROUND),
    "sky_horizon_glow": dict(
        group="sky", ar="16:9",
        idea="bottom band — the warm gradient the land dissolves up into",
        prompt=(
            "photograph of a sunset horizon glow only, a broad smooth gradient from deep amber and "
            "burnt orange at the base up through rose into pale blue, faint volcanic haze "
            "thickening the lowest band, no clouds, no sun disc, nothing but graded air, natural "
            "color, photographic, nothing stylised"),
        no=f"{NO_GROUND}, sun disc, clouds"),

    # ---- the river margin (idea #6) ----------------------------------------------------------
    # habitat_map.py caught this: five organisms (Borealosuchus, Basilemys, the gar, the guitarfish
    # ray, Champsosaurus) need a freshwater river margin, and it is currently distant braided sand.
    "river_margin_macro": dict(
        group="river", ar="3:2",
        idea="close-up river margin — five organisms live here and it's currently distant sand",
        prompt=(
            "photograph of the close-up margin of a slow freshwater river, wet dark sand shelving "
            "into shallow tea-coloured water, rippled silt bars and scattered water-worn pebbles, "
            "a half-sunk driftwood snag, horsetails and ferns crowding the bank behind, fine "
            f"debris line marking the last high water, {WARM} skimming across the wet sand, "
            "natural color, photographic, nothing stylised"),
        no=f"{NO_LIFE}, sky, mountains, waterfall, boats"),

    # ---- the burrow cutaway (idea #7) --------------------------------------------------------
    # The one plate that ties the two habitat systems into a single continuous world: the viewer
    # should be able to follow a tunnel from surface leaf litter down into the soil ribbon.
    "burrow_cutaway": dict(
        group="burrow", ar="3:2",
        idea="cutaway tying surface litter to the soil ribbon — one continuous world",
        prompt=(
            "cutaway cross-section photograph of soil seen from the side as if a trench wall had "
            "been cut clean, the top centimetres of dark leaf litter and root mat at the very top, "
            "a smooth open burrow tunnel descending from that surface through the earth and "
            "widening into a rounded hollow nest chamber lined with dry plant fibre, fine pale "
            "roots threading the surrounding soil, distinct earth layers darkening with depth, "
            "even soft light inside the cut, natural color, photographic, scientific accuracy, "
            "nothing stylised"),
        no=f"{NO_LIFE}, sky, horizon, diagram, labels, arrows, illustration"),

    # ---- underwater detail passes (idea #8) --------------------------------------------------
    # The ocean is the emptiest quarter of the plate. Three passes, shallow to deep, each blended
    # into its own depth band rather than one "underwater scene" laid over the whole wedge.
    "ocean_algae_fringe": dict(
        group="ocean", ar="3:2",
        idea="shelf band — the sunlit fringe that makes the shallows feel inhabited",
        prompt=(
            "underwater photograph of a sunlit shallow seafloor fringe, dense ribbons of brown and "
            "olive algae swaying over pale rippled sand, encrusting growth on scattered rock, "
            "bright dappled caustic light patterns moving across the bottom, clear turquoise "
            "water, natural color, photographic, nothing stylised"),
        no=f"{NO_LIFE}, fish, coral reef, divers, boats, sky, surface"),
    "ocean_shell_beds": dict(
        group="ocean", ar="3:2",
        idea="the strata/ocean contact — a pavement of metre-wide Inoceramus, CR31's declared home",
        # RESHOOT 2026-07-29. Eric spotted the placement — "the spot for the shells is gonna be right
        # at the base of the strata hitting the ocean" — and that fixes the content question too. The
        # old prompt asked for generic shell hash and the intent (the seafloor IS accumulated death,
        # the same accuracy argument as the strata) never read; unread intent is failed intent.
        #
        # The roster already named the answer: CR31 Inoceramus reached 1-2 m. A floor paved with
        # metre-wide clams is accurate, dramatic, legible at poster scale, AND gives a roster
        # organism its declared home, which shell hash never could. Scale has to be stated in the
        # prompt or MJ returns a beach of thumbnail cockles.
        prompt=(
            "underwater photograph of a seafloor paved with enormous fossil clams, huge thick-shelled "
            "bivalves each as wide as a manhole cover lying half-buried in grey-green mud, heavy "
            "concentric growth ribbing across every shell, some valves still paired and gaping, "
            "others broken into curved plates, packed edge to edge into a dense pavement receding "
            f"away from the camera, fine silt settling over them, {SUBSURFACE}, natural color, "
            "photographic, nothing stylised"),
        no=f"{NO_LIFE}, living animals, fish, coral reef, divers, sky, surface, "
           f"small shells, cockles, scallops, beach, sand dollar, starfish"),
    "ocean_marine_snow": dict(
        group="ocean", ar="3:2",
        idea="abyss band — the only texture the void gets, and the thing that proves it's water",
        prompt=(
            "underwater photograph of the open deep sea in near darkness, drifting marine snow "
            "falling slowly through the water column, thousands of tiny pale organic particles "
            "suspended at every distance, a single faint shaft of light from far above dying out "
            "into black, immense empty water, natural color, photographic, nothing stylised"),
        no=f"{NO_LIFE}, fish, jellyfish, seafloor, ground, coral, submarine, sky, surface"),

    # ---- the 2026-07-28 criticisms, where code got us most of the way but a plate gets us all --
    # Each of these replaces something the build currently synthesises. The synthesised version is
    # good enough to compose against and deliberately not good enough to ship.

    "ocean_shelf_recede": dict(
        group="ocean", ar="3:2",
        idea="the sunlit shallow zone — NOT the drop-off; that moved into code (build_backdrop SEAFLOOR)",
        # Worth being explicit about why this one exists. The plate we have is a beautiful render of
        # a sheer cliff face seen straight on, dropping into black across the whole frame. There is
        # no mask, grade or crop that turns that into a shelf receding away from the viewer, because
        # the geometry is baked into the pixels — build_backdrop.py now harvests only its sunlit
        # shallows and builds the drop-off in code. This prompt asks for the geometry directly:
        # oblique, converging, with the far end of the shelf edge visibly smaller than the near end.
        # Rewritten 2026-07-29, twice, and the second rewrite taught the more useful lesson.
        #
        # First version asked for a shelf edge and got eight close-up underwater sand dunes:
        # **"shelf edge" is a subject noun and MJ answers subject nouns with a hero close-up.**
        # Recession is not a subject, it is a camera position — so this version leads with where
        # the camera is and how far away everything is.
        #
        # That worked, and produced open receding water with no drop-off in it at all, which looked
        # like a second failure and was not: **this slot no longer feeds the drop-off.** The build
        # cover-fits it into the TOP two-thirds of the water column and fades it downward, so it is
        # the sunlit shallow zone, and `SEAFLOOR` builds the break and the slope underneath it in
        # code. The prompt had been written against the slot's old job. Check what consumes a slot
        # before blaming the render.
        prompt=(
            "wide angle underwater photograph taken from high above the seafloor looking far out "
            "across it, a vast pale sandy plain stretching away from the camera into the distance "
            "and finally dropping out of sight over a low distant edge into deep blue darkness, "
            "the far edge thin and small with distance, enormous empty open water above the plain, "
            "shafts of sunlight coming down from a surface far overhead, everything sharp from "
            "near to far, immense sense of scale and distance, clear water grading from pale "
            "turquoise in the shallows to navy at the horizon, natural color, photographic, "
            "nothing stylised"),
        no=f"{NO_LIFE}, sand dune, close-up, macro, steep slope, ridge, diagonal crest, wave, "
           f"vertical cliff face, fish, coral reef, divers, boats, sky, land, beach"),
    "sky_squall_cell": dict(
        group="sky", ar="3:2",
        idea="a second weather — the plate never varies its hour (criticism #9)",
        prompt=(
            "photograph of a distant rain squall crossing an open plain, one discrete storm cell "
            "with a dark flat cloud base and a visible grey curtain of rain trailing beneath it and "
            "leaning with the wind, the ground under it in shadow and desaturated, clear warm "
            "sunlit air on either side of the cell, the rest of the sky untouched, natural color, "
            "photographic, nothing stylised"),
        no=f"{NO_LIFE}, lightning, tornado, rainbow, mountains, trees, buildings, overcast sky"),
    "land_left_bench": dict(
        group="land", ar="3:2",
        idea="mid-distance terrain incident for the empty left third (criticism #5)",
        prompt=(
            "photograph of the middle distance of a broad open floodplain, a low eroded bench or "
            "terrace stepping up out of the flat ground and running away obliquely, its edge cut "
            "into shallow bays by run-off, scattered boulders and low scrub along the lip, soft "
            f"aerial haze thickening behind it, {WARM}, natural color, photographic, "
            "nothing stylised"),
        no=f"{NO_LIFE}, {NO_MODERN}, mountains, volcano, water, sky filling the frame, roads"),
    "volcano_monument": dict(
        group="land", ar="3:2",
        idea="the cone as an ISOLATED subject — cropping it out of a landscape brings its sky with it",
        # Why this slot exists (2026-07-29): the monument has been harvested out of
        # `v5_volcano_terraces`, which means the patch carries that render's own sky. At mid-frame
        # that was survivable. Moved to the left corner against the new sky triptych it is not:
        # haze it enough to hide the patch edges and the cone vanishes, clear it enough to see the
        # cone and the rectangle shows. There is no setting that wins, because the source is a crop
        # of a landscape rather than a subject. So: shoot the cone against plain sky, so it can be
        # knocked out and composited like an organism instead of blended like a region.
        # RESHOOT 2026-07-29. Eric: "i think our volcano is lame, it needs to be a life ending
        # monster." The old prompt was built to SUPPRESS drama — its --no list excluded lava flow,
        # fire and a glowing crater outright — because criticism #7 wanted the cone subordinate to
        # the T. rex. That constraint is now met by other means: the monument has been pushed into
        # the corner at 30% width and sits behind aerial perspective, so it can be violent without
        # competing for the eye. Position, not meekness, is what keeps it a monument.
        #
        # And for THIS volume the violence is the point. The Deccan flood basalts are the second
        # K-Pg killer, already on the plate as the sulphate veil high in the sky (build_backdrop
        # §4d2). A polite stratovolcano undersells the thesis. Volcanic lightning is asked for
        # because it is real, it is spectacular, and almost no paleoart uses it.
        prompt=(
            "photograph of a colossal erupting volcano seen from far away across flat ground, the "
            "whole mountain isolated against clean empty pale sky with nothing else in the frame, "
            "an immense black ash column punching vertically into the stratosphere and flattening "
            "into a vast spreading anvil cloud far overhead, branching volcanic lightning crawling "
            "inside the dark column, the summit crater glowing incandescent orange, a pyroclastic "
            "density current boiling down one flank in a grey avalanche, glowing lava streaking the "
            "upper slopes, the ash so dense it dims the sun behind it, steep flanks scarred by old "
            "flows, apocalyptic scale, low warm sunlight raking the left flank, natural color, "
            "photographic, nothing stylised"),
        no=f"{NO_LIFE}, foreground, trees, rocks in front, city, roads, lake, ocean, "
           f"other mountains, mountain range, cartoon, illustration"),
    "geo_volcanic_ash": dict(
        group="land", ar="3:2",
        idea="the geological window's subject — the ash that becomes bed L06 in the cutaway",
        # Eric's idea, and the content is the argument: this is bentonite, and bentonite IS L06 in
        # geology_hellcreek.json — "ash fall from the scene's volcano, the datable marker". The
        # window on the cone shows the material that becomes a named layer at the other end of the
        # plate. The existing `tex_bentonite` tile cannot do it: a window has to look INTO
        # something, and a flat texture swatch composites as a floating slab.
        # RESHOOT WANTED (2026-07-29). The first plate is technically excellent and unusable: asking
        # for "pale grey" ash got a brilliant white subject, and a white subject cannot be composited
        # into a low-orange sunset world in any position. It was tried in the sky (read as a floating
        # boulder), on the plain (read as a pale rock), and warm-tinted at 0.9 (better, still a lump).
        # Value, not hue, is the blocker: nothing else in that quarter of the plate is near white.
        # So the light is now specified as the scene's own — the same low golden key every micro plate
        # is shot under — and the ash is asked for damp and warm-toned rather than fresh and bright.
        prompt=(
            "extreme close photograph looking into a freshly fallen bed of volcanic ash, deep soft "
            "drifts of fine damp warm-grey ash with a cracked crusted surface, one broken edge "
            "showing the delicate layering beneath, scattered dark angular lapilli and one larger "
            "volcanic bomb half buried, fine ash still settling in the air, real depth into the "
            "drift, warm low golden sunset key light raking in from the upper right, long soft "
            "shadows, late-day amber tone through the whole frame, mid-toned not bright, "
            "natural color, photographic, nothing stylised"),
        no=f"{NO_WORLD}, snow, ice, sand dune, flat texture swatch, powder, flour, smoke, "
           f"white, bright white, overexposed, blown highlights, cool grey, blue light, daylight"),
    "land_lava_flow": dict(
        group="land", ar="3:2",
        idea="a lava flow ON the plain at mid distance — the eruption reaching the ground",
        # Written 2026-07-29 after the close-up magma plates failed at this job. They are a metre from
        # a vent; this slot needs the camera a few hundred metres back, because the plate has to read
        # as GROUND. Lava's legibility is the contrast between near-black crust and incandescent
        # channels, so both are asked for explicitly, and the low camera is stated first — "lava flow"
        # alone is a subject noun and MJ answers subject nouns with a hero close-up.
        prompt=(
            "wide landscape photograph taken from a few hundred metres away and slightly above, "
            "looking across a broad open plain, a long braided lava flow creeping across the middle "
            "distance from left to right, thick near-black crusted basalt surface broken by a network "
            "of narrow incandescent orange cracks, the crust matte and dark and clearly the dominant "
            "surface, a few brighter molten channels, low heat shimmer above it, dry open ground "
            f"beyond, {WARM}, deep perspective, natural color, photographic, nothing stylised"),
        no=f"{NO_LIFE}, close-up, macro, fountain, spatter, curtain of fire, volcano cone, "
           f"mountain, ocean, forest, bright white, overexposed"),
    "geo_magma_vent": dict(
        group="land", ar="3:2",
        idea="the magma window — the volcano's own interior, at the top of the Law #2 cascade",
        # Eric, 2026-07-29: a magma window on the cone, like the underground ones. It completes a
        # cascade the poster can now show in one glance: molten rock in the vent, the ash it throws,
        # the bentonite bed that ash becomes, and the section that bed sits in — four windows onto
        # one material at four points in its life. That is the accuracy moat as *composition*.
        # STEP-UP 2026-07-29. Eric: "we can step up our magma game." The first plate is a quiet
        # crack in cooled crust — accurate, and far too calm to sit at the foot of a life-ending
        # monster. A Deccan-style FISSURE eruption is both more dramatic and more correct for the
        # volume: the flood basalts came out of ground cracks, not a single polite vent. Asking for
        # the curtain of fire and the spatter gives the window motion, which is what the still crack
        # never had.
        prompt=(
            "extreme close photograph of a violent fissure eruption in a crusted lava field, a "
            "roaring curtain of molten rock fountaining up out of a long ground crack, brilliant "
            "white-hot and yellow at the base going deep orange higher up, molten spatter thrown in "
            "arcs, a glowing river of lava running away from the fissure, black cooled crust broken "
            "into plates with incandescent glow showing between them, violent heat shimmer, dense "
            "sparks and embers in the air, the molten rock clearly far brighter than the dark crust, "
            "real depth down into the fissure, natural color, photographic, nothing stylised"),
        no=f"{NO_WORLD}, fire, flames, campfire, forge, furnace, metal, molten steel, "
           f"fireworks, sun, illustration"),
    "air_insect_swarm": dict(
        group="air", ar="3:2",
        idea="macro-scale insects near the window — the sky as habitat at the OTHER end of Law #2",
        prompt=(
            "extreme macro photograph of a swarm of small flying insects caught against warm "
            "backlight, dozens of tiny bodies at every distance with translucent wings blurred by "
            "motion, dense in the middle of the frame and thinning outward, deep bokeh behind "
            f"them, {WARM} rimming each one, shallow depth of field, natural color, photographic, "
            "nothing stylised"),
        no=f"{NO_WORLD}, butterflies, bees on flowers, birds, people"),
}

GROUPS = ("micro", "sky", "river", "burrow", "ocean", "land", "air")


def build(slot: str) -> str:
    p = PLATES[slot]
    return f"{p['prompt']} --style raw --ar {p['ar']} --no {p['no']}"


def have(slot: str) -> bool:
    return (CAND / f"{slot}.png").exists()


def emit(slot: str) -> None:
    p = PLATES[slot]
    mark = "have" if have(slot) else "MISSING"
    print(f"# {slot}  [{p['group']}]  {mark}")
    print(f"#   {p['idea']}")
    print(f"#   lands as: living_past/plates/candidates/{slot}.png")
    print(build(slot))
    print()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Living Past MJ back-plate component prompts")
    ap.add_argument("slot", nargs="?", help="slot name, e.g. micro_log_interior")
    ap.add_argument("--all", action="store_true", help="print every slot")
    ap.add_argument("--group", choices=GROUPS, help="print one group only")
    ap.add_argument("--missing", action="store_true",
                    help="restrict to slots with no candidate PNG yet")
    ap.add_argument("--fire", action="store_true",
                    help="bare prompts, one per line, for a firehose executor")
    args = ap.parse_args(argv)

    if args.slot:
        if args.slot not in PLATES:
            print(f"unknown slot {args.slot}; have {', '.join(PLATES)}", file=sys.stderr)
            return 1
        sel = [args.slot]
    elif args.all or args.group or args.missing or args.fire:
        sel = [s for s in PLATES if not args.group or PLATES[s]["group"] == args.group]
    else:
        ap.print_help()
        return 1

    if args.missing:
        sel = [s for s in sel if not have(s)]
    if not sel:
        print("# nothing to do — every selected slot already has a candidate PNG")
        return 0

    if args.fire:
        for s in sel:
            print(build(s))
        return 0
    for s in sel:
        emit(s)
    print(f"# {len(sel)} slot(s).  Personalization stays OFF in MJ (see MJ_FIREHOSE.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
