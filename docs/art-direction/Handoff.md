# MathMine · Visual production handoff

## 17 December 2026 | 15 | A mill wheel that could really turn, sums on every problem, wider piles

**Why.** Gabe saw that the water fell straight onto the top of the wheel, which can't turn it, and that the channel's posts ran through the wheel. He also found the cart push gave no equation, and that the piles on offer always added up to the answer.

**Mill layout (keep it physical).** The channel now runs above the paddles. Its posts stand left of the wheel, and a mast with two stays holds up the far end. A fixed spout (`SPOUT` in `mill_art.py`) carries the water past the top of the wheel, so it pours onto the far side. Those paddles fill and drop, so the wheel turns clockwise, the way `m.angle` grows. A chain from the axle drives the small gear, so no shaft crosses the paddles. Any redraw must keep water landing on the downward side and nothing passing through the wheel.

**Sums.** Every problem shows its sum in the bottom bar from the start: `? + ? = 10`, or `4 + ? = 10` when some are already in. The ramp's steps are numbered while the pushes are chosen.

**Piles.** `spread()` in `piles.py` adds a small and a big pile that do not fit, so every rack has six piles. Racks are wider, so pile art must still read at the narrow size (`m.unit` can drop to about 6 px a part).

## 17 December 2026 | 14 | The ferry works in simple shapes, so World 1 is complete

**What is playable.** The homes now lead to the ferry, and the ferry reaches the caves. World 1 has 22 problems from the mill onward. Gabe plays the ferry once before its art starts.

**Where to work.** Edit [ferry_art.py](../../lantern/ferry_art.py). Leave `ferry.py` alone: it owns steps, saves, positions and timing.

| Beat | Drawn by | State to read |
|---|---|---|
| `ferry.hull_patch`, then the slide into the water | `hull`, `cradle` | `m.boat`, phases `leak` and `launch` |
| `ferry.rudder_fit` | `rudder`, `blade` | phases `wobble` and `hang` |
| `ferry.line_thread` | `haul_line` | `ring_point(i, need)`, phase `slack` |
| `ferry.board` | `crew`, `people` | phase `board`, `m.pos` |
| `ferry.haul_upstream` | `hull`, `way` | `m.trip` (0 dock, 1 caves), phases `drift` and `haul` |
| `scene.cave_flashes` | `caves` | `m.step == DONE` |

**Counts change.** Boards, pegs, rings and pulls all come from the job. `ferry.part_stand` is not used, because the helpers bring each part when it is needed.

## 17 December 2026 | 13 | The crank has a job at the mill

**What changed.** Gabe could see no reason to untie the raft or make a crank. Now the house parts on the raft are too heavy to carry, and the hoist beside it has an empty crank socket. The child makes the crank, it fits the hoist, and turning it lifts the parts onto the cart. Untying is no longer a step, so skip `raft.unlash` and `mill.crank_handover` in the animation list. This replaces the lathe row in entry 12. The route still has 18 problems.

| Beat | Drawn by in `mill_art.py` | State to read |
|---|---|---|
| Empty socket blinks until the crank is made | `hoist` | `m.step == CRANK` |
| The lathe turns, then the crank moves to the socket | `dial`, `hoist` | phases `jam` and `lathe` |
| The parts go up one mark for each turn | `lifted`, `house_parts`, `lift_marks` | `m.load` (0 raft, 1 top), phase `drop` (too few or too many) |
| Down onto the cart | `lifted`, `cart` | phase `load` |

**Keep the four plank bundles on the raft.** The boardwalk uses them for the rails. Only the supports, roofs and family bundles go on the cart.

**No × beside a number.** Gabe read "2×" as "2 times". A chosen number has a red badge with an up arrow on its corner (`chip` in `site_art.py`). The red crosses on extra parts in the scene stay.

## 17 December 2026 | 12 | Distances, turns and sums that grow

**What changed.** Gabe's rule: anything with a measured distance or a number of turns is a problem. The route now has 18 problems. Sums also get harder as the child gets them right, up to 16, so **every count below can change during play**.

| Problem | Drawn by | State to read |
|---|---|---|
| Turn the sluice gate up to its mark | `gauge`, `channel` in `mill_art.py` | `m.job`, phase `stick` (rises part way, drops) |
| Pull the raft from where it is to the landing | `distance`, `raft` | `m.space_rect(i)`, phases `tow` and `drift` |
| Turn the lathe, two problems | `dial` | `dial_point(i, need)`, `m.cut`, phases `jam` and `lathe` |
| Push the cart up, one push for each step | `ramp`, `cart` in `boardwalk_art.py` | `m.pushed`, phase `slide` (rolls back) |

**Never paint a fixed count.** Rope gaps, gate marks, raft spaces, dial pegs, ramp steps, walkway boards, shingles and rungs all come from `m.job.need`, `m.steps`, `m.roof(h)` or `m.ladder(h)`. Only the 5 channel gaps, 8 paddles, the rails of ten and the house supports are fixed. Piles of more than about 16 parts in total are drawn narrower (`m.unit`).

## 17 December 2026 | 11 | More problems at every place

**What changed.** Gabe asked for more math after playing World 1. Steps that were only a button press are now problems, so the route has 14 instead of 6. Entries 09 and 10 still apply, with these additions.

| New problem | Drawn by | State to read |
|---|---|---|
| Tie the snapped towline, 7 gaps | `towline` in `mill_art.py` | `m.placed`, phases `snap` and `reseat` |
| Pull the raft 9 spaces on a number line | `distance`, `raft` | phases `tow` and `drift` (floats back) |
| Lay the missing ramp steps, 10 in all | `ramp` in `boardwalk_art.py` | `m.job`, `m.laid`, phase `tilt` |
| Mend the walkway, 8 boards in all | `walkway` | same |
| Shingle the roofs, 6 and 10 | `places`, `house` in `homes_art.py` | phases `slip` and `roof` |
| Mend the ladders, 6 and 8 rungs | `ladder` | `m.laid`, phase `slip` |

**Numbers change.** Each game uses one of three sets (`variant`). Never paint a fixed number of piles, planks or standing supports into the art. The piles, sums and labels come from `rack`, `pile_sum` and `pile_pointers` in `site_art.py`.

**Keep placed parts different from the blink.** `COLORS` avoids the blinking gold, so the empty places stand out.

## 17 December 2026 | 10 | The boardwalk and homes work in simple shapes (F4 and F5)

**What is playable.** The mill now leads to the high boardwalk, then to the two homes. On the boardwalk, the raft's bundles of 6, 7, 4 and 3 planks become two rails of ten, and the cart carries the roof kits and supports up. At the homes, the child picks either house, carries over the missing supports (2 + 3 and 3 + 4), raises the roof and walks the family in. The ferry is not built.

**When to animate.** As with the mill in entry 09, Gabe plays each scene first. Then the F4 and F5 rows of [the World 1 animation list](../Campaign-Plan.md#world-1-animation-list) can start, plus the family walks. Do not animate the ferry rows yet.

**Where to work.** Edit [boardwalk_art.py](../../lantern/boardwalk_art.py) and [homes_art.py](../../lantern/homes_art.py). The sky, river, hero and beetle are shared by all three scenes in [site_art.py](../../lantern/site_art.py). Leave `boardwalk.py`, `homes.py` and `site.py` alone: they own steps, saves, positions and timing.

| Beat | Drawn by | State to read |
|---|---|---|
| `boardwalk.rail_build` | `rails`, `plank`, `ramp` | `m.groups`, `m.active`, phases `tilt` and `rise` |
| `boardwalk.cart_roll` | `cart` | `m.cart` (position, also drives the wheels), phase `unload` |
| `home.supports_fill` | `house`, `supports` | `m.carry`, `m.stages`, phases `lean` and `prop` |
| `home.roof_place` | `house` | phase `roof` |
| `family.walk_in`, `pip.walk_right` | `family`, `animal` | `m.families`, `m.leading`, phase `home` |
| `home.pennant_move`, `home.workshop_open` | `flag`, `house` | phase `home` |

**Keep the alerts.** Each scene's `alert` function gives the red banner that explains a wrong try. Gabe got stuck at the mill without it. Each scene's `pointers` function lights up what can be clicked next, because Gabe could not tell that the paddle piles were clickable. Keep both, and draw piles so they look like things to pick up. **Gabe's rule: wherever something must be added, that place blinks.** `blink` and `spotlight` in `site_art.py` do this for gaps, slots, rails, supports, roofs and work spots. Finished art must keep it. Keep the gold arrow where the water must land and the crosses on extra boards.

**Keep readable.** Planks, gaps and supports must stay countable. Both rails must show where ten ends, so a short or long rail is obvious. The pennant currently jumps to the house with no travel motion.

## 16 December 2026 | 09 | The mill works in simple shapes (F2 and F3)

**What is playable.** Cross the bridge and press Space. The child fills the channel, fits the paddles, resets the rope, opens the sluice, winches the raft in, unties it and receives the pump crank. The courtyard is now reachable only from its demo.

**When to animate.** Gabe plays it once first, because the layout may still move. After that, the F2 and F3 rows of [the World 1 animation list](../Campaign-Plan.md#world-1-animation-list) can start, plus `millwright.idle`, `millwright.lever`, `millwright.lathe` and `beetle.hint`. For F4 and F5, see entry 10. The ferry is not built, so do not animate it yet.

**Where to work.** Replace drawing functions in [lantern/mill_art.py](../../lantern/mill_art.py) one at a time and put sprites in `assets/lantern/`. Leave [lantern/mill.py](../../lantern/mill.py) alone: it owns steps, saves, positions and timing. Ask before changing a value in `TIMES`, `SPOTS` or `HOTSPOTS`.

| Beat | Drawn by | State to read |
|---|---|---|
| `mill.trough_place`, `mill.channel_flow`, `mill.sluice` | `channel`, `trough`, `falling` | `m.groups`, `m.wet`, phases `spill` and `flow` |
| `mill.rim_splash` | `wheel`, `falling` | phase `flow` |
| `mill.paddle_fit`, `mill.wheel_turn`, `mill.gear_train` | `wheel`, `paddle`, `gear` | `m.angle` (the only wheel clock), phases `seat` and `start` |
| `mill.towline_reseat`, `mill.towline_taut`, `mill.winch_disengage` | `winch`, `towline`, `rope` | `m.drum`, phases `reseat` and `tow` |
| `mill.raft_tow`, `raft.unlash` | `raft` | `m.raft`, `m.tow`, phase `unlash` |
| `millwright.lathe`, `mill.crank_handover` | `shed`, `crank`, `millwright` | phase `lathe` |
| `beetle.hint` | `actors` in `site_art.py` | `m.hinting` |

**Keep readable.** Each channel section and paddle must stay countable, with its pile's color. Gaps and empty slots need a clear outline. The path from the falls to the wheel, gears, drum, rope and raft must stay visible. A wrong test takes nothing away. `mill.trough_place` and `mill.paddle_fit` have no travel motion yet: parts appear in place when chosen.

## 16 December 2026 | 08 | Campaign plan locked

**Start with [The night the river rose](../Campaign-Plan.md), Draft 2.** Gabe approved the route after review. This entry replaces 07's "What changes in the draft" and "Next review" paragraphs. The design rule and compatibility notes in 07 still apply. No game, save format, asset or installer changes in entry 08. For the current source build, note that in addition to Entry 06 (Lantern Crossing and Kingdom), the source tree now includes per-child profiles ([systems/profiles.py](../../systems/profiles.py), [ui/profile_ui.py](../../ui/profile_ui.py)) and Tickets 01–03 in Classic ([systems/progress.py](../../systems/progress.py), [systems/supply.py](../../systems/supply.py), 46 passing tests; see [the implementation plan](../audit-2026-12-16/Implementation-Plan.md)).

**What the locked route changes for art.** The opening adds the millwright naming the three cold castle windows. World 1 has two homes, not three: Pip's boatyard loft (hull and rudder) and the rope maker's treehouse (haul line). The raft also carries twenty deck planks for F4's two rails and two labeled workshop bundles; Pip stays at the village dock waving the ferry off (matching the village ending). After F3 the mill lathe turns a pump crank that the player carries to the caves. In World 2 the grate and bypass gate are one build, and the pump's stream also drives the lift. In World 3 the launch rail is folded into the glider build, and each pilot flies home with a ferry piece (the torn rib, the clip case). World 4 drops the heating pipes. The parent dragon has a frost-stiff folded wing that thaws in the warm nursery. The six boxes are the dragon's crested cradle boxes, stacked on the keepers' cart from World 2 onward. The lantern beetle is the hint system: it flies to the broken link and pulses. The plan's "Decisions from review" table lists every change by step.

**Animation scope.** The plan ends with the exact World 1 animation list, grouped by build, with the existing beats to reuse. Do not start World 2 to 4 animation. Animate each World 1 beat only after its action works with simple shapes. Playtest the existing Lantern Crossing first (plan, "Before production", item 1).

## 16 December 2026 | 07 | Campaign design review

**Start with [The night the river rose](../Campaign-Plan.md).** Gabe requested a plan for peer review before further development. Current work stops at the proposal. No game, save format, asset or installer changes in entry 07. Entry 06 remains the source build reference.

**Design rule.** Each world has a disaster, people who need help, a visible end state and a physical route to the next rescue. Require every proposed build to identify the blocked action, the source of its materials, the quantity the child manipulates, what it actually operates or supplies and who uses it next. Delete or merge any build whose removal leaves the rescue intact. Visual effects should make those connections easier to see.

**What changes in the draft.** The current bridge opens a mixed-operation courtyard, where two completed sites unlock a castle. The draft keeps the crossing in the forest. The wheel powers a visible winch that retrieves village timber. The three homes restore ferry service. The castle appears in the distance and stays cold until the last world. The player brings twelve stones in six boxes up the mountain and turns the empty boxes into six cradles. Keep the old scene available as an art reference. Do not add projects to its checklist.

**Next review.** Use the questions at the end of the proposal. Consolidate feedback by step ID and resolve weak dependencies before assigning art or code. If the route is accepted, test the bridge, winch and raft first with simple shapes. The key observation is whether a child can explain why the raft moves and what its timber is for. Defer new animations until the corresponding action works.

**Compatibility.** The Classic keys in `world/biomes.py` are stacklands, crumble_caves, factor_forest and dividing_desert. The proposed forest teaches addition. Do not identify it with Classic's multiplication forest by name or silently remap old progress. Preserve Classic and Lantern saves and defer migration decisions. Continue batching installer builds at distribution checkpoints.

## 16 December 2026 | 06 | The Lantern Kingdom in the source build

**Start here.** Watch the [15-second lighting and motion reel](MathMine-Moonlight.mp4) and the [playable sequence](MathMine-Kingdom.mp4). These use the live renderer. The reel hides the interface and includes 2x crops. The playthrough uses scripted mouse and keyboard input, a temporary in-memory bridge checkpoint and the game's audio cues. Still frames show [arrival](moon.png), [subtraction](drops.png), [castle](egg.png), [hatching](hatch.png), [fireworks](festival.png) and [idle](kingdom.png).

**Release boundary.** Entry 04 is still the last packaged installer. Entries 05 and 06 are source changes. Keep the installer untouched until Gabe requests a distribution checkpoint. Then check all four courtyard PNGs, the new Python modules and both save paths in the packaged build. The demo launcher needs the source checkout, Python and Pygame.

### Play and verify

1. Double-click [Play-Kingdom-Demo.cmd](../../Play-Kingdom-Demo.cmd) or run `python main.py --kingdom-demo`. This creates a pathless Scene. Use Escape then Rebuild courtyard or Show full courtyard to test either state without opening any save.
2. In normal play, cross the bridge and press Space or click the prompt. The bridge pennant controls the coral or mint cloth on all four towers. Click the treehouse or mill first. Arrows or WASD move, 1 through 3 select sites and Space walks to an available site. Click an answer or use 1 through 3 by screen position. Escape closes the puzzle. Pause freezes the clock and offers reduced motion.
3. Build a sapling and treehouse, a wheel and working mill, then the lights and castle. Each stage has one fixed missing-number puzzle with a counting aid. A first miss gives numerical feedback. Reclicking the disabled answer does nothing. A second miss on the second puzzle removes the first stage locally. A correct solve resets that site's miss count. Preserve completed projects and the crossing.
4. Click the egg or press Space. A 2.72 second hatch leads into a 4.8 second celebration. The dragon follows the player. Click the castle to replay the festival, or a completed tree or mill to trigger a sparkle. Use Bridge or B to return. A confirmed Replay adventure clears both chapters.
5. Normal play uses the same `saves/lantern.json` checkpoint as the bridge. Keys `kingdom.levels`, `kingdom.misses`, `kingdom.hatched` and `at_castle` are optional on old saves. Restore stable progress in roam mode. A player who left before hatching can choose Wake the dragon egg. Classic retains its own save. No separate player slots yet.

### Animation notes for the next artist

- [kingdom.py](../../lantern/kingdom.py) owns progression, input, millisecond clock and follower positions. [court_art.py](../../lantern/court_art.py) draws at 800 by 600. [scene.py](../../lantern/scene.py) owns checkpoints. [play.py](../../lantern/play.py) routes controls and bell cues. Keep time-based motion independent of render speed and preserve the reduced-motion branch.
- [courtyard.png](../../assets/lantern/courtyard.png) supplies the moon, garden and water. In `river`, successive streaks accelerate along each drop, spray follows short arcs, ripples expand at impact and broken reflections shift between the lilies. Check both waterfall lips after any layout change. Keep the moon clear of the pause control and the lower cascade clear of the mill plaque.
- [grove.png](../../assets/lantern/grove.png) draws at (5,5) sized 222 by 277. The two window banks center on (93,87) and (158,129). Separate phases, pane shading and additive amber light suggest two hearths. Preserve the painted window frames. Check the glow at 2x before changing its intensity.
- [palace.png](../../assets/lantern/palace.png) draws at (184,3) sized 432 by 288. Mask the original cloth when loading. POLES holds source pixel anchors for the four flags. Keep the pole edge pinned, propagate folds toward the tip and let the heavy gate banners sway less. Check both pennant colors.
- [hatchling.png](../../assets/lantern/hatchling.png) is a four-column, two-row atlas. The first five frames take the egg through emergence. Frames 4 and 5 idle and 6 and 7 fly. Keep egg input gated until the castle reveal ends.

### Reproduction and next work

Run `python -B -m unittest discover -s tests -v` and `python -B docs/art-direction/check_reference.py`. The 15 tests include both project orders, rollback, reload, preview isolation, pause, reduced motion and changes in individual animated regions. Recreate the film with `python -B tools/preview_crossing.py --kingdom --movie` and the silent reel with `python -B tools/preview_crossing.py --details`. Both video commands require FFmpeg on PATH.

This is one outdoor courtyard with six fixed questions. The longer [campaign pitch](Lantern-Kingdom.md) remains a backlog. During the next playtest, check whether each child discovers both sites, counts the missing units and knows how to recover after a miss. Next priorities are varied question sets with equivalent visual hints, individual save slots for shared devices, and more interactive uses for finished buildings. Verify on the children's hardware before distribution.

## 16 December 2026 · 05 · Recovery and repair in the source build

**Release policy** — Gabe wants changes batched. Work and test from source. Keep the existing installer intact until a distribution checkpoint. At release time build once and run packaging verification. The current installer is still entry 04 and lacks these changes.

**Current behavior** — First miss gives feedback without loss. A second and third committed miss each detach one piece from the current crossing, capped at two. Identical repeat submits without editing, incomplete input, closing the tray and selecting stones cause no damage. Failed rope tasks loosen deck boards. Failed post tasks loosen rope. The first deck is guided. Do not remove the pennant or any completed project. A correct answer banks the player's solution. One missing-addend question repairs all loose pieces. Misses on this short repair do not increase damage. Save the warning, loss and pending solution across sessions. The brief fall animation is optional under reduced motion.

**Classic change** — Reopen the last filled slot of the active blueprint instead of charging portal energy or evicting the child. Allow at most two outstanding repairs. Rebuilding a previously credited slot restores progress without awarding points, charge or mastery a second time. Keep the existing Classic difficulty and unlock issues separate.

**Evidence** — [Gameplay recording](MathMine-Repairs.mp4), [detaching board](live-repair-fall.png), [deck repair](live-repair-deck.png), [rope repair](live-repair-rope.png). Reproduce with `python -B tools/preview_crossing.py --movie --repairs`. The 10 tests from `python -B -m unittest discover -s tests -v` passed. Validate the penalty's pacing with each child during the next hands-on session. Look for a pause to think before the next attempt and whether they can recover independently. If they get stuck, shorten the repair before adding more penalties.

**Art backlog** — The walk, pickup, flight, crossing, celebration, breakaway and repair beats are playable. Current repairs restore pieces with a sparkle and wood cue. Further animation polish is optional. The next environment requires a ruined courtyard with separate construction layers, tree growth and lift poses, a mill wheel and water channels, then an egg and hatchling sequence. These assets are still at concept stage.

## 16 December 2026 · 04 · Windows family build

The [Windows packaging guide](../../tools/windows/README.md) covers the offline x64 installer and Desktop shortcut. The packaged launcher passes a per-user save path to the crossing and sets the Classic working directory outside the versioned install. The packaged content is entry 02 plus the Classic crash fix. Entry 03 remains a proposal.

## 16 December 2026 · 03 · Proposed campaign

Read [The Lantern Kingdom](Lantern-Kingdom.md) for the post-bridge campaign pitch, route choices, construction mechanics, animation beats and K0–K3 milestones. [The festival painting](lantern-kingdom.png) is a late-game concept. No gameplay changes in this entry. Entry 02 remains the current build. For campaign work begin with profile isolation, then prove the courtyard choice and return trip before producing the full castle.

## 16 December 2026 · 02 · Playable Lantern Crossing

**Current status** — Local working tree based on 1c619b2. The crossing now launches from [main.py](../../main.py) or [Play-MathMine.cmd](../../Play-MathMine.cmd). It is a standalone playable vertical slice with a separate checkpoint, outside the Classic progression system. Escape → Classic worlds or `python main.py --classic` starts the old game. Do not infer that the four biomes or P0 gameplay backlog are finished. The earlier handoff below is historical.

**Review the actual build** — [22.52-second recording](MathMine-Crossing.mp4) · [arrival](live-start.png) · [guided deck](live-build.png) · [rope](live-rail.png) · [retry](live-miss.png) · [posts](live-posts.png) · [crossing](live-walk.png) · [celebration](live-win.png) · [pause](live-menu.png). The movie uses scripted clicks and the real Pygame renderer with a software mix of its audio cues. No edits to the gameplay frames. The menu image was captured separately.

![Actual game view](live-walk.png)

### Implementation map

| Location | Responsibility and constraints |
|---|---|
| [scene.py](../../lantern/scene.py) | Tile routing, timing, committed splits, eligibility, retry behavior, flag and follow state. At 158 ms per tile the explorer moves on a 32 px grid. Slots grant credit on commit. Reload resolves to the completed part. A single local checkpoint uses temporary-file replacement. Unreadable saves are left in place and disable writes for that session. |
| [art.py](../../lantern/art.py) | Layer order, props, glints, hinged plus sign, shadow and additive-looking alpha halos, sprite atlas lookup, frame timing, flight, placement, particles and flag. Sprites use foot anchors and runtime horizontal flips. Worksite geometry is rendered independently of the bank art. |
| [play.py](../../lantern/play.py) | Mouse routing, keyboard focus, tray reveal, glyphs drawn from state, audio, menus and letterboxing. Escape closes crafting. A second Escape opens options. Click Build or focus it with the arrow keys and press Enter. Changing motion or sound checkpoints immediately. |
| [Environment](../../assets/lantern/banks.png), [explorer](../../assets/lantern/explorer.png), [beetle](../../assets/lantern/friend.png) | Original generated project assets based on the reference paintings. The first is clean scenery without baked player, puzzle, bridge or HUD. Two transparent sprite sheets hold 4 × 4 and 4 × 2 evenly spaced cells. Runtime alpha bounds trim each frame. Keep atlas order stable or update indices in Painter. |
| [main.py](../../main.py) | Dispatch crossing or Classic. Classic captures the feedback reason before expiry and returns to play in the hub. All other Classic difficulty and save issues in the audit remain separate work. |
| [Preview driver](../../tools/preview_crossing.py) and [tests](../../tests/test_lantern.py) | Temporary in-memory scene for visual checks. SDL dummy drivers for tests, temporary checkpoints and separate regression coverage of Classic. |

### Evidence and open gates

* `python -B -m unittest discover -s tests -v` passed 8 tests, including both rail pairs in both orders, failed attempts and correction, keyboard traversal, blocked water, save/resume during placement, pause, reduced motion, 30/60/120 Hz presentation timing, atlas/viewport geometry and Classic penalty expiry.
* `python -B tools/preview_crossing.py --movie` completed with splits [1, 3, 2]. This command regenerates seven game frames and the film. Use `--out` with a temporary directory for experiments. FFmpeg is only needed for the movie. The original reference preflight also requires Pillow.
* A separate dummy-window smoke test exercised application startup, movement, pause and quit with a temporary checkpoint. A 3,600-frame native idle/walk simulation after 60 warm-up frames measured about 0.78 ms median and 0.96 ms at the 95th percentile for update plus draw. This excludes the OS display, scaling, swap and frame limiter. Full hardware QA and child observation are outstanding.
* **Deviations from A1–A5.** The runtime uses a fixed illustrated bank layer plus dynamic scenery, sprites, geometry and effects. It does not yet have a fully modular terrain tileset, custom font, independent leaf and backpack rigs, all directional action poses, spoken hints or a general animation editor. Foot-anchored sprite sizes follow atlas alpha bounds. Collision uses tiles, and the JSON remains a design fixture. Motion is time-based. The game records construction state and choice of flag, not exact coordinates, child profiles or longitudinal mastery. The limited tutorial supplies are independent of Classic inventory. The four-world color script remains concept art.

### Next smallest task

Play on the target Windows display with each child separately. Start a replay only with permission to replace that child's crossing checkpoint, or use an isolated save path. Check whether they recognize both stones, can swap out a wrong operand, notice the four caps and voluntarily cross. Listen for cue balance and check readability on the intended monitor. Record observed difficulty before revising the opening. For engineering, continue Classic ticket 01 coaching and 02 profile isolation before merging progress. For art, review the turn and pickup cycles at native scale and author missing left/up/down-specific pickup keys if needed. Preserve the reference and current live captures for comparison.

## 16 December 2026 · 01 · Visual development

**Baseline** — 1c619b2 plus local audit files. No runtime edits. This is a pre-production package. The user responded positively to the early visuals. Final approval, an in-engine look test and family playtesting remain open.

**Start** — [Art assessment and visual targets](Art-Direction.md) → [production guide](Production-Guide.md) → [scene reference](crossing-spec.json). For gameplay follow [the original priority order](../audit-2026-12-16/Implementation-Plan.md). Do not treat the old project_state.md feature list as the next sprint.

**Completed** — Reviewed the existing capture sheets and Python render paths. Read the supplied glossary. Generated and inspected [arrival](arrival.png), [guided crafting](craft.png), [completed crossing](crossing.png), [turnaround and poses](poses.png) and [world color script](biomes.png). Retained these as concept references only. The earlier audit folder holds the running game's screenshots. The art direction takes precedence for visual details of the crossing.

**Next art task A1** — Build the isolated, deterministic blockout. Prove framing, input, gap counts, foot pivots and passage constraints using the JSON. Save clean before/after captures. Leave the live route unchanged until gameplay tickets 01–03 pass. A1 through A5 are pending. No sprite exports or animation clips exist for this direction yet.

**Validation** — From the repository root run `python -B docs/art-direction/check_reference.py` to check the five PNGs, document links, composition bounds and tutorial fixture. This is a preflight check only. For a future runtime change use temporary saves, run the gameplay regression suite once added, and review real in-engine stills and motion on Windows. Do not infer runtime success from reference validation.

**Result at handoff** — `python -B docs/art-direction/check_reference.py` passed for all five images, local links, layout and tutorial fixtures. `git diff --check -- README.md` reported no whitespace errors. No live gameplay changes were tested in this art pass.

## Next entry template

- Date, branch, baseline and ticket
- Files edited and why
- Commands run, results and evidence paths
- Decisions, changed assumptions and unresolved risks
- Next smallest task and its acceptance test
