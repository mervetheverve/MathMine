# MathMine · Art and animation production guide

**Implementation update** — Read the latest [handoff entry](Handoff.md) first. The guide below is the original target specification. The standalone playable chapter, deviations and unverified gates are recorded in that entry.

**Handoff 01 · 16 December 2026 · pre-production**  
Read [Art Direction](Art-Direction.md) for the five visual targets. Use [crossing-spec.json](crossing-spec.json) for proposed dimensions and event times. This technical design document (TDD) covers presentation of the first playable **vertical slice**, one complete crossing with the intended art, movement, input, feedback and persistence. It supplements the gameplay [implementation plan](../audit-2026-12-16/Implementation-Plan.md). No ticket here has shipped.

## Start here

1. Check the working tree and active branch. Preserve uncommitted work, family saves and current sprites. Read the linked plan, especially tickets 01–05. The older project_state.md contains obsolete two-world notes. The runtime already has four operation maps.
2. For an **art task**, start A1 below in a separate scene harness. For a **gameplay task**, retain the original P0 order, starting with the three-miss crash. The art harness can use fixture data until safety, persistence and progression tickets 01–03 pass. Do not expose the new route in normal play before those checks.
3. The visual authority is the arrival concept for staging, poses for silhouettes, craft for material and grouping, crossing for emotion, biomes for palette only. The JSON and the guide resolve painted inconsistencies. For this scene these specifications replace the earlier 28 px visible hero, global HUD layout and generic station treatment. The existing hitbox and map scale stay intact.
4. Keep production art independent of the five reference paintings. Do not slice the pose board, warp a concept image into animation, flatten a scene into a backdrop or ship a baked numeral. Export original pixel sprites by layer. Use the repository for source artwork and exports. No requirement to change engine.

## A1 · Blockout and camera

Build a small Pygame scene in a proposed `tools/preview_crossing.py`, reusing the game's rendering path. Begin with flat-color stand-ins and real, runtime-rendered numbers. Hold the three compositions at 800 × 600 before drawing detail. A fixture should step through arrival, one pickup, guided preview, independent attempt, retry, three part completions, first crossing and reload. Add a seed, pause, single-step and screenshot options. Avoid writing player data. Label debug overlays separately from clean review captures.

* **Projection.** Orthographic overhead with visible vertical faces. World X increases to the right, Y downward. Keep square 32 px cells. Use a fixed 25 × 19 tile scene at origin, cropping the last 8 px of ornamental ground. Row and column indices start at zero. Only rows 8–14 are navigable. Keep the river blocked for its full height, including at crop edges. The existing camera subtracts HUD height. Bypass that offset for this scene and overlay the interface. Never pan when the tray opens.
* **Blocking.** Hero at (4,10), then stone 1 at (7,10), stone 2 at (10,10), near landing at columns 12–13, water 14–19, far landing 20–21, beetle (22,10). Keep rows 10–11 unobstructed on both banks. Put the plus sign within the workshop bounds. A station trigger on the left landing allows the same build interaction as the workshop. Provide a clear prompt on approach. Allow workshop access from row 8 under the door. The companion has no collision.
* **World geometry.** The bridge occupies x 384–703, y 320–383. Three 64 px panels fill the 192 px water gap. Five 64 px rope segments span both landings and the deck. Show a single counted rail at the top edge. A continuous, undecorated near rope is decorative after completion. Four end posts stand on the banks. Keep guides pale and visually distinct from permanent posts. For the last part reveal two fixed uprights in place, then await the missing pair. Use a safety ribbon and a closed latch until all three parts are committed. Both ends must connect to usable ground.
* **Staging.** Draw foliage mainly at the outer edges. Put microdetail in the canopy and riverbank. Avoid an even distribution of flowers, pebbles or flicker. Keep the horizon out of frame. Test a grayscale thumbnail at 25% size. The path, child and gap should survive reduction.
* **Interaction zones.** Keep the 28 × 28 player footprint inside its tile. Use a separate centered 24 × 24 pickup hitbox. On contact reserve the inventory item once and start the visual pickup at the interpolated hand position. Trigger the visible contact when the player reaches the tile, not on the first logical grid update. Before full inventory, do not remove the stone unless the insert succeeded. If full, leave it grounded and offer Swap.
* **Tray safety.** While a tray is active pause locomotion and disallow accidental world actions. Launch it from the fixed worksite or workshop. Never obscure an active selectable item. In free exploration use a compact bag that moves away from the player or collapses automatically in lower rows. Include a persistent manual way to inspect it.

**Fixture supply.** Start with an empty tutorial bag. For the rail, stage the four values in order at (5,9), (8,9), (5,12), (8,12). For the posts, return unused tutorial stones to the bench and present 1, 2 and 3 directly in the tray. The fixed 2 is part of the world and never consumes an inventory item. Keep ordinary profile inventory separate. For these small tasks accept two operands only. Draw the rail seam after the first chosen quantity, including when the pair is reversed.

**Review A1** — A child can reach both pickups, open the tray from the near bank, and see all three ghost cells. Flood-fill shows no bridge bypass until the last part. Toggle the tray repeatedly. The world stays anchored. Save a clean blockout capture beside its comparison notes.

## A2 · Art bible and asset pipeline

Draw at the logical resolution on an integer pixel grid. Use 1–2 px deep-ink outlines around interactive objects, a light upper-left bevel and a darker lower-right edge. Round corners by stepped clusters. Give foreground objects stronger contrast than background scenery. Limit each material to a shadow, local color, lit face and optional glint. Use a few authored clusters to imply texture. Avoid procedural noise on number faces, filtered resizing, gradients across digits or a white outline around every prop.

| Swatches | Function |
|---|---|
| Ink #171A35 · panel #24203A · ivory #FFF0CC | Text and numerals, dark wooden UI, number face and light text |
| Gold #FFC554 · cyan #74F4EE | Goal and main action, keyboard or mouse focus. Add brackets and a pressed edge. |
| Orange #F57831 · leaf #75CB8C · coral #F05D4D | Hero cap, growth and profile flag. No error coding by hue alone. |
| Petrol #09354A · moss #A5B349 · river #088C98 · timber #D98243 | Canopy shadow, clearing, water base, construction |

Use these as starting swatches, not a color limit. Use ink on ivory or gold and ivory on panel for copy. Keep glow off glyphs. Check the final composite, including shadows and alpha. Aim for at least 4.5:1 for body text and 3:1 for important non-text boundaries as internal review thresholds.

**Exports.** Keep editable source under proposed `art-src/lantern/` with layer names and provenance. Export lossless RGBA PNGs under `assets/lantern/`. Use a transparent canvas, no premultiplied fringe, untrimmed consistent frame sizes and integer pivots measured from the top-left. Maintain a manifest for asset ID, relative path, size, pivot, frame count, durations, looping, artist/source and license. Frame strips run left to right from 00. One action and facing per strip. Example ID and path are `hero.walk.right` and `hero/walk_right.png`. Do not regenerate legacy assets over authored ones.

| Asset group | Frame size and anchor | Required content for first playable |
|---|---|---|
| Hero | 64 × 96, foot pivot (32,90) | Four facings. Per facing 2 idle, 4 walk. Add right-facing 3 pickup and 4 cheer poses plus left variants. For vertical pickup use facing idle and hand sparkle until vertical actions are authored. Leaf attached or a synchronized layer. |
| Beetle | 56 × 56, ground pivot (28,50) | Rest 2, alert 2, hop 3, flight 4, land 2. Left and right. Separate 3 glow intensities, ground shadow and trail. |
| Number stone | 56 × 56, (28,52) | One chipped face, one wide variant for 3 digits, shadow and selection brackets. Draw glyph and optional pip overlay from data. Use at least two cells between wide variants. |
| Ground and river | 32 × 32, top-left | 3 quiet grass tiles, path transitions, both banks and bends, 4 water frames, foam, rock, reflection, foreground canopy clusters. Use seeded weighted variation. |
| Workshop | 288 × 176, bottom center | Fixed shell, roof, door, lamp, hanging plus sign and contact shadow. Separate sign pivot at the hook. |
| Crossing | Panel 64 × 64, top-left | Two landings, 3 ghost outlines, 3 deck faces with interchangeable marks, rope segment × 5, guides, ribbon, latch, four 24 × 48 capped posts, flagpole and 2 pennants × 4 frames. |
| Interface and effects | Native sizes | Nine-slice quest/tray frames, active/pressed/disabled button, focus brackets, keycaps, bridge and part icons, swap, hand, leaf and groove marks. Dust and glint frames 8–16 px. |

**Review A2** — Show one in-engine beauty frame before exporting full cycles. Compare silhouettes with [poses.png](poses.png). At 1×, recognize the cap, backpack, light, plus and stone digits without zooming. Missing images are errors in preview/QA. Preserve legacy fallbacks for older maps. Report any color or spacing changes in the handoff.

## A3 · Animation and game feel

Use a pause-aware clock in milliseconds for presentation. Keep movement simulation stable. Round only the final draw position. Keyframes below give timing and intent. Authored pixel poses should change discretely. Interpolate world positions and opacity. Avoid stretching finished sprites to simulate limb motion.

| Track | Timing and key poses | Implementation detail |
|---|---|---|
| Hero idle | Inhale 900 ms, exhale 1100 ms. Occasional 100 ms blink every 3–6 s. | Head rises 1 px, feet stay fixed. The leaf settles one pose after the head. Stop idles during input. |
| Walk | Alternate left contact, passing, right contact, passing. One contact per accepted tile, passing at mid-slide. | Baseline slide is 6 updates, cooldown 8 at 60 frames per second. Use actual slide progress. The boot takes weight on arrival. Backpack lags by 1 px. Leaf bends backward then overshoots 1 px at stop. Use one 2 px bounce, never both baked and procedural. |
| Pickup | 0 ms bend, 45 ms touch, 90 ms lift, 120 ms settle | Use the planted foot as pivot. The number moves into a bag chip with a short arc. Emit three tiny sparks on contact. Do not interrupt continuous movement. A moving pickup uses the arm overlay only. |
| Beetle waiting | 2.4 s breathing loop. Antennae lift in 160 ms on first pickup. | Glow radius shifts 2 px slowly. Glance at gap after 3 s of inactivity. Cue controls after 6 s once. No repeated nagging. |
| Deck response | 90 ms anticipation, 150 ms rise by 8 px, 170 ms land, 80 ms settle | Legs tuck, antennae trail, wings open. Contact shadow stays on bank and narrows at apex. |
| Rail response | Hover 5 px above bank, 2 px drift over 1.6 s. Wings 4 poses at 12 poses/s. | Flutter in short bursts. Hold still during reading. No rapid changes in light intensity. |
| Final response | 100 ms crouch, 160 ms launch, 240 ms arc upward, then follow | Move to a point roughly 48 px behind and 28 px above the child using a 180 ms trail of sampled positions. Clamp to viewport, ease out on stop, clear history on teleport. Avoid overlapping player, stone and prompt rectangles. |
| Cheer | 0/80/220/360/460 ms neutral, crouch, apex 10 px, landing, neutral | A first-completion flourish only. Input cancels it immediately. Keep collision rooted. Pennant unfurls over 300 ms, then loops over 1.2 s. |
| Environment | Water 4 frames at 4 poses/s, staggered by channel. Sign sways 2 px over 3 s. | Keep highlights downstream of math. Lamp stays steady. Budget one drifting petal every 3–5 s and at most three in view. Suspend decoration while the player studies a problem. |

### The build beat

Single source of truth is the accepted domain event for a unique project/slot. Consume the items, award credit, advance the durable part state and checkpoint once. Render the transition from a frozen before/after snapshot. Animation completion cannot award a second time. A reload draws the settled result. A skip applies the same end frame. Reject a second submission while the first is resolving.

| Time after accepted Build | Image and sound cue |
|---|---|
| 0–80 ms | Depress the button by 2 px. Hold the equation. Pull operands inward 3 px for anticipation. Short dry tap. |
| 80–300 ms | Move unit groups along a shallow arc from the tray to the worksite. Keep each group distinct. Use an ease-out curve. Dim other prompts only. |
| 300–500 ms | Land deck units at 300/375/450 ms, rail units at 300/350/400/450/500 ms, or the two missing posts at 300/400 ms. One wood tick per group, a brass catch on the last. Show a local dust puff. |
| 500–750 ms | Settle rope or plank by 2 px. Trigger the corresponding beetle reaction. Keep the completed quantity visible. Retract the ribbon on the last build. Restore control no later than 750 ms. |
| After settle | Update the goal. The final part prompts a pennant choice with a default and a way to change it later. Let the player walk. A short musical stinger and at most three star motes accompany the first crossing. No auto-run or forced cutscene. |

**Retry** — Keep the camera and selected stones still. Draw the shortage or excess in 150 ms, play a soft hollow tap once and move focus to a replaceable item. Display the explanation until the player acts. No tremor or flash. Distinguish invalid order, incomplete selection and genuine mismatch. Never replay a penalty for a held key.

**Reduced motion** — Freeze nonessential loops, glow and flutter. Keep still outlined poses for rest, alert and follow. Remove arcs, bounce and particles. Replace the build with a direct state change within 100 ms and persistent grouped marks. Keep controls and audio independent. Pausing freezes timers, returning from pause must not fast-forward them.

## A4 · User interface and implementation map

The user interface (UI) should keep the world visible. The user experience (UX) test is whether the child can predict what a selection will change. The heads-up display (HUD) should not present the underlying skill model.

* Quest plaque at (12,12), 220 × 56. Part icon left, “Make 3” right. Dark solid fill with 2 px brass rim. One 28 px bold face for goals, 24–32 px numerals and 18 px short instructions. Measure glyph bounds with the actual bundled font. Fit 144 and 300. Use a documented, redistributable font and keep its license. Verify ×, ÷, − and ? or draw the math symbols explicitly.
* Tray at (8,440), 784 × 152. The upper band holds two 52 px operand slots, operator, equals, result and a 180 × 56 Build button at the right. The lower band is either the grouped unit strip or the inventory picker with eight 52 px slots and 8 px gaps. Activate an operand to reopen the picker. After the second choice show the strip in guided mode. Keep order badges. A fixed operand has a pin icon. For independent attempts show neutral slots with no correctness cue. For four-operand legacy tasks use a wider equation area with measured bounds.
* Support arrows to navigate, Space to select, Enter to build, Escape to back out, pointer clicks and visible focus return. A press-and-release activates once. Show required controls near the interaction on first use. Focus has a double cyan bracket, selection adds a number badge, disabled actions show a reason. Keep text and button hit areas separate. Use at least 48 px for primary controls.
* Scale the logical surface by the largest fitting integer when possible, center with letterboxing and use nearest-neighbor scaling. Map pointer positions through the inverse transform, reject bars and test 800 × 600, 1280 × 720, 1600 × 1200 and 1920 × 1080. Offer a window that fits the desktop. For a smaller viewport explicitly test any fractional fallback for legibility.

| Existing code | Integration work |
|---|---|
| settings.py, main.py | Add scene-specific viewport, rendering order and input mapping. Update the presentation clock in crafting and feedback too. The existing particle update only runs during play. Keep game state changes outside draw calls. |
| assets/sprite_loader.py, tools/generate_sprites.py | Add a separate manifest loader, cache frames after display creation, validate size and transparency. The legacy tile loader expects four fixed names. Namespace new exports and leave the old generator isolated. |
| world/biomes.py, world/tilemap.py | Author a crossing fixture, separate visual layers from walkability and replace alternating floor indices with stable variants for this map. Current is_wall only recognizes wall codes. Route movement, spawn and validation through the same passability rule. |
| player/player.py | Preserve the logical rect. Compute visual feet from interpolated top-left plus (14,28), subtract pivot (32,90) and camera. Sort by interpolated feet, not the destination rect. Avoid altering pickup reach. |
| world/entities.py | Split stone art from collision. The old rect includes glow. Preserve actual tier in data even if legacy visuals clamp to 3. Cache numeral surfaces. Give companion, sign and bridge named animation states. |
| systems/blueprint.py and proposed project renderer | Identify parts by stable IDs. Restore partial builds and cosmetic choice. Draw ground, shore, rear rail, shadows, Y-sorted characters and props, low front trim, effects, HUD, then tray and pause. Prevent front trim hiding faces or foot placement. |
| ui/menu.py, ui/hud.py, ui/blueprint_ui.py, ui/crafting_ui.py, ui/feedback_ui.py | Share type scale, nine-slice frames, focus model and icon assets. Remove duplicate goal text in the slice. Keep trial selection separate from evaluation. Preserve the feedback destination before dismissal. |
| systems/particles.py, systems/sounds.py | Separate cosmetic random stream from math generation. Pool or cache glints and alpha steps if profiling warrants. Route pickup, placement, retry and crossing cues through one event per action. No visual instruction depends on audio. |

## A5 · Quality assurance and sign-off

**Quality assurance (QA)** runs on the target Windows computer as well as headless. Each review is a gate for the next art batch. Initial performance target is 60 frames per second at native resolution. Measure update plus draw separately from deliberate frame-cap waits. Report median and 95th percentile over a 60-second loop after warm-up. Investigate sustained missed frames or a 95th percentile above 16.7 ms. These are targets, not measured results.

- [ ] A1 blockout, A2 native still, A3 motion review and A4 input pass have separate evidence. Capture first frame, pickup, full bag, wrong rail, guided and independent trials, deck, ropes, posts, crossing, restored bridge and pause.
- [ ] Compare at 1×, 2× and grayscale. No missing glyph, stretched pixel, mismatched cursor, number overlap, texture seam, actor jitter, hidden exit or different camera framing between states.
- [ ] Exercise both facings, four directions, quick reversals, repeated Enter, pause during flight, close during every build phase, profile switch, restored flag and reduced motion. One persistent reward per solution. Save and reload never rerun a flourish or lose bridge access.
- [ ] Run 30, 60 and 120 Hz presentation simulations. Build cue order and elapsed duration agree within one rendered frame. No frame-dependent puzzle changes. With sound muted and motion reduced the player can still identify what changed.
- [ ] Confirm both solutions for 5, fixed 2 plus another 2, mismatch correction and coaching. No hint leak on independent probes. Retest the legacy four maps and saves.
- [ ] Observe each child separately using the questions in the art direction and gameplay plan. Record observations separately from design predictions. Defer new world production until the crossing is readable, rewarding and stable.

**Close each handoff** by appending date, branch/commit or working tree, last completed ticket, changed paths, exact commands and results, reviewed screenshots, known limitations and next smallest action to [Handoff.md](Handoff.md). Update the JSON and both linked documents together when changing dimensions or timing. No silent changes to tutorial math.

### Vocabulary used in production

Jason W. Bay's [glossary](https://www.gameindustrycareerguide.com/video-game-development-terms-glossary/) informs the terms used above. In this repository the gameplay plan serves as the working game design document (GDD), this guide covers the art TDD, the PNGs are concept art, a sprite is an individual drawable bitmap, and a keyframe fixes a pose or value at a named instant. A hitbox controls contact. The slice is an early build to playtest before broader production. A polish pass refines behavior after it works. The following craft terms supplement that introductory glossary.

| Term | Meaning here |
|---|---|
| Blockout / beauty frame | First test composition with simple shapes, then judge one fully dressed frame in the real renderer. |
| Turnaround / silhouette | Consistent character views and the recognizable shape visible without internal detail. |
| Pivot / sprite strip / atlas | Anchor shared across frames, a row of animation frames, or a packed texture with named regions. |
| Anticipation / follow-through / secondary motion | Crouch before takeoff, settle after contact, and leaf motion that supports the main gesture. |
| Diegetic feedback / affordance | The bridge itself communicates success. Its outlined gap suggests where the player can build. |
| Nine-slice / Z-order / culling | Resize panels without stretching corners, control draw order, and skip offscreen work. |
| VFX / audio cues | Visual effects such as dust and glints, paired with timed sounds such as a latch click. |
