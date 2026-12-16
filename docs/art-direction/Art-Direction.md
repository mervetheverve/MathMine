# MathMine · The lantern crossing

**Build update** — This document records the concept phase. The [playable chapter and validation notes](Handoff.md) now supersede its status. [Watch the in-engine recording](MathMine-Crossing.mp4).

**Visual development review · 16 December 2026 · pre-production · game baseline 1c619b2**

A child in an orange leaf cap sees a little light on the far side of the water. Two stones are within reach. The instant the player sees where those stones fit, the river becomes a puzzle. The first reward is a way across. The lasting reward is the friend who follows you home.

![Proposed first playable view of the Stacklands](arrival.png)

**Direction** — Make a warm, tactile woodland construction adventure in three-quarter pixel art. Give the child enough quiet space to think, then let the world move when an idea works. Use the orange cap, chipped ivory stones and beetle glow as recurring visual signatures. Keep the camera close enough to read the beetle's reaction.

**Status** — Five original concept images and a proposed technical specification. The PNGs show intended player experience. They contain painted lettering, nonuniform pixels and small continuity differences. Rebuild them as layered assets with runtime numerals and controls. No changes to the current game or saves. No child has tested this direction yet.

**Read next** · [Art production and motion specification](Production-Guide.md) · [Machine-readable staging reference](crossing-spec.json) · [Design and engineering backlog](../audit-2026-12-16/Implementation-Plan.md)

## 01 / Review of the current build

The following are captures of the existing game, including a real selection of 1 and 5 before the choice was changed to 1 and 2. The four-world comparison is linked below. I compared the frames with the actual render, movement and asset code. The visual findings are design judgments. Timing observations below come from the implementation.

![Current title, hub, Stacklands, station, feedback and next task](../audit-2026-12-16/first-play.png)

| Moment | Strength to keep | Friction and art direction |
|---|---|---|
| Title and home | Few decisions, one distinct unlocked portal | Plain type and a mostly empty gray room give no preview of the adventure. Use the child's restored workshop as the title backdrop. Offer two large picture profiles with avatar, project silhouette and a distinct pennant. Show Continue first for existing progress. |
| Navigation | The overhead view makes distances and obstacles understandable | At 800 × 600 the tiny body inside the 28 px frame almost disappears. A saturated field of repeating texture draws more attention than the character. Enlarge the visible sprite independently of collision. Give the ground broad, quiet color shapes. |
| Objective | “Make 3” is short, high contrast and easy to scan | The centered banner can mask objects, dots need interpretation, and the bottom panel competes with the exit. Move the objective to reserved space, pair it with a picture of the part, and show progress in the construction itself. |
| Collecting | Hovering stones, sparkle feedback, real numbers rendered from data | White digits on gray have weak separation. Repeated squares make the station, treasure and architecture too similar. Use a dark numeral on a light, chipped face, a recognizable roofline and a unique profile for each portal. |
| Crafting | Selection order badges and a large equation explain the relationship | A large centered window darkens the place you are changing. A lone operation looks selectable. Anchor choices at the bottom, keep the worksite lit and give the button a physical verb. |
| Error and success | A visible change immediately acknowledges the input | Red flash, an obscured hint and a large green result panel take over. The star rendered as a missing glyph on this Windows setup. Use actual geometry to show excess or shortage and draw small icons as sprites. |
| Completion | The templates already name tangible projects | Completion produces a score and a new target without placing the promised structure. Keep the solved part in the world and give it a use. On return, the same flag and companion should be visible. |
| Travel | The four terrain palettes already differentiate locations | [Current worlds](../audit-2026-12-16/worlds.png) share the same visual grammar of rectangular walls, operator crate and floating blocks. Give each operation a landmark, silhouette and distinctive motion. |

**Technical strengths.** The existing bitmap cache, two-dimensional tilemap, four directions, interpolated step, independent block bobbing, dynamic numerals and particle system are useful. Preserve them where they serve the new art. The main constraints are the current sprite origins, checkerboard floor selection, two walking poses, fixed-size labels, 80 px permanent heads-up display and collision tied to some artwork bounds. See the production guide for specific changes.

## 02 / What it should feel like

### Curiosity · arrive and read the room

Use the opening frame above as the composition target. At a glance the player should see the orange child, read 1 and 2, notice an interruption in the path, then spot a living light. The dark canopy acts as a frame. A sunlit clearing protects the numerals. No coin trail, quest arrow or permanent score competes with the goal. The workshop teaches what the plus symbol means, while the landing lets the player build without backtracking.

On the first idle pause, the beetle lifts its head. On a longer pause, show a small footprint and arrow key near the child. Conceal that cue on movement. Support an optional spoken goal. No idle timer takes away progress.

### Concentration · see a quantity fit

![Guided practice at the near landing. One unit and two more match the three missing sections.](craft.png)

The equation, strip and physical gap express the same idea in three ways. Each unit has the same width. Preserve a seam at every unit and a stronger notch between addends. Connect the first addend to a leaf mark and the second to a pair of parallel grooves so color is optional. The gold Build button has a pressed face and a visible keyboard focus outline.

This is the **guided preview** after both stones are selected. For an independent challenge, keep the target visible, show a question mark for the result and withhold fitted lengths and success signals until commitment. Never let a glowing button or the beetle disclose a correct choice. Allow any legal attempt. Offer the guided view on request and mark that attempt assisted.

**Recovery example.** For a rail needing 5, a player joins 1 and 3. Leave both operands where they are. Fit four solid units beside one outlined space. Show “One more” with a hand pointing to the empty position. Allow replacement of the 3 with a 4. With 2 and 4, hatch the single overhanging unit and say “One too many.” Keep the character engaged and the beetle attentive. No loss animation. In independent mode show this only after submission.

### Delight · cross something you built

![Completed crossing with the beetle following the player and a leaf pennant](crossing.png)

The child controls the run. A short flutter, a wood clack and the first glow trail mark the payoff. The frame with no interface is a moment during the first crossing. Restore navigation cues afterward and retain pause access throughout. The flag remains on later visits. Save the companion unlock at completion and start its follow behavior when the player begins crossing.

**Continuity decisions.** Keep both banks, the workshop plus sign, left and right landings and camera fixed across all three states. The completed painting simplifies the sign and changes post spacing. Use the numerical specification for geometry. The first picture's landing supports are existing dark anchor blocks. Four new bright capped uprights will become the counted posts. Additional vertical seams in wood are texture only. These details keep the actual math legible.

| Project beat | What changes | How the child reads it |
|---|---|---|
| Deck · make 3 | Lay three equal wood panels across the gap from left to right | The first panel has a leaf, then two with grooves. The beetle lifts its head. No crossing yet. |
| Rail · make 5 | Stretch five equal rope sections across the whole span including both landings, on temporary guides | Divide the rope into 1 + 4 or 2 + 3 with knots. The beetle hovers. A visible safety ribbon keeps the unfinished route closed. |
| Posts · 2 + □ = 4 | Show two fixed capped posts as the given quantity, then add the missing two to the other end | Four bright caps remain. Retract guides and ribbon. Raise the chosen pennant on a post, open collision and let the beetle join the child. |

These numbers belong to tutorial geometry. Later larger values should use a measured insert, bundles of ten or repeated build units. Never stretch the same three outlines to stand for thirteen pieces.

## 03 / Character direction

![Explorer turnaround, action key poses and beetle expressions](poses.png)

**Explorer.** Preserve the silhouette in all four directions. The leaf leans opposite travel, the cap frames the face, and the backpack identifies the rear view. Keep the eyes and forward boot legible before adding knit stitches or buckles. The child is a capable maker. A miss gets a thoughtful glance toward the gap, never a slump. Profile variations can change hair, skin, clothing and pennant while retaining the signature cap shape and strong value contrast.

**Lantern beetle.** This non-player character (NPC) is the player's emotional readout. The poses show resting, watching, rising and following. Keep black eyes against a light face, a rounded dark shell and a single gold light. Antennae carry expression when the face is only a few pixels tall. During math it looks at the work, never at the correct stone. It cannot block movement or cover a digit.

## 04 / A color script for four worlds

![Stacklands, Crumble Caves, Factor Forest and Dividing Desert environment studies](biomes.png)

| Environment | Dominant shapes and light | Physical verb and motion |
|---|---|---|
| Stacklands · addition | Round canopy, warm plank rectangles, turquoise channel | Join. Boards seat left to right with visible seams, then a rope settles in a shallow arc. |
| Crumble Caves · subtraction | Violet crystal facets, vertical amber hoist, dark shaft | Remove. Slide selected ballast into a side bin, hold the remainder in view, then raise the lift one marked increment per removed unit. |
| Factor Forest · multiplication | Giant bell flowers, shafts of mint light, orderly beds | Grow. Reveal rows of equal size one row at a time. Keep row and column markers fixed during a rotation demonstration. |
| Dividing Desert · division | Apricot arches, blue runnels, circular basins | Share. Send a bead to each basin in turn, then pause after each round. A remainder stays in the source. |

Treat the board as environmental concept art. Derive crop, basin and ballast counts from game state. Keep the same overhead projection in the desert and omit the distant sky visible in the painting. Later maps should reuse the hero, core palette, glyphs and response timing. Only the Stacklands crossing enters first production.

**Home and menu extension.** Turn the gray hub into a workshop courtyard. Use a timber arch, hoist, flower trellis and tiled fountain for destination silhouettes. Give locked entries a physical latch and a short condition shown on approach. Place the full name in a screen-space plate away from the door. Keep a path home and let the profile menu show the actual completed structures. Pause uses a small navy panel, a clear Resume control, sound and reduced-motion toggles, and save status.

## 05 / Art review gate

Before expanding scope, show the proposed first in-engine frame without verbal instructions. Ask each child to point to their character, the things they can collect and the place that needs fixing. Watch which direction they go. After the first build ask “What did those stones make?” After returning, ask what they recognize. Record the child's explanation, help requested and voluntary replay separately. If they choose the workshop before seeing the bridge, reduce workshop light and increase separation around the gap. If they can state the equation but cannot point to its parts, repair the mapping before adding effects.

**Vocabulary and provenance.** The production language follows Jason W. Bay's [Game Development Terms and Glossary](https://www.gameindustrycareerguide.com/video-game-development-terms-glossary/), consulted 16 December 2026. The guide below applies its terms in working context. Pixel scales, keyframe timing, animation principles, palettes, design decisions and test budgets are project recommendations. All five concept images were generated for this review, with the arrival frame as the visual reference for the others.
