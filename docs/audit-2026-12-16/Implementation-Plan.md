# MathMine | Implementation plan for future agents

**Status of tickets 01–03 in the Classic worlds, 16 December 2026.** Built and tested: coaching without penalties, a profile per child, resumable worlds, guaranteed solvable stones, confirmed portals and unlocking only the next world. A world is complete when its portal is full and one of its projects is finished. Not built: the mastery gates, calibration, hidden-result probes and review visits in ticket 03, which the campaign review below defers. Evidence for them is already recorded in each save under `history`. Progress lives in `systems/progress.py`, stone supply in `systems/supply.py` and profiles in `systems/profiles.py`. The Lantern chapters keep their own repair mechanic and save format, now stored per profile.

**Campaign review · 16 December 2026.** See [the mission proposal](../Campaign-Plan.md) and [handoff entry 07](../art-direction/Handoff.md). Defer the old bridge-only unlock, mastery gates, portal progression and courtyard sequence. Keep technical findings about saves, accessible supplies and independent skill evidence for later planning.

**Playable chapter update** — [Handoff 02](../art-direction/Handoff.md) supersedes the planning status below. The crossing runs independently from Classic worlds. The Classic feedback-expiration crash now has a guard and regression test. Continue the rest of tickets 01–03 before integrating the two progression systems.

**Visual development update, 16 December 2026.** Read the [art handoff](../art-direction/Handoff.md) before tickets 04–05. The [production guide](../art-direction/Production-Guide.md) supersedes the earlier visual sizing and timing suggestions for the crossing. Keep the 28 px collision footprint, use a separately anchored 64 × 96 sprite canvas and a full-screen world with an overlay tray. The three tutorial tasks build three deck panels, five rope segments, then four capped posts with two given. Keep those counts constant. Use a separate measured insert for larger values. The art blockout may run independently while gameplay tickets 01–03 remain the integration prerequisites.

Read [the audit](MathMine-Audit.md) first. This is proposed work. No runtime changes are included in the audit. Use MathMine as the working title and preserve MathCraft save compatibility. Confirm the public title before commissioning a logo.

## Milestone and operating rules

Deliver one complete, replayable journey from choosing a profile through building a bridge, crossing it, returning home and reopening the game. Keep Python and Pygame, the overhead view, number pickups, blueprint slots and the four existing maps. Defer a new engine, multiplayer, currencies, daily streaks, procedural worlds and additional biomes. Preserve access to existing content during development.

Start with the first incomplete ticket below. Recheck the current branch, inspect local instructions and run the preceding tests. Use temporary save paths, deterministic random seeds and dummy video/audio for automated tests. Never write test progress to a family save. Keep each ticket independently reviewable. Record changed files, test output, screenshots of changed states, unresolved risks and the next ticket in the handoff. Update the README and mark stale sections of project_state.md when behavior changes.

### 01 · Make every retry safe | P0

**Touch** main.py event and update handlers, ui/feedback_ui.py, systems/feedback.py, systems/difficulty.py. Add tests/test_attempts.py.

1. Reproduce the crash in the audit before changing it. Replace the three-miss eviction and charge loss with coaching. Store an explicit destination for feedback at submission time. A panel timer must never decide which world or operation exists. Return to crafting only inside a playable biome with a station and enough items.
2. Give an attempt a slot ID, ordered item IDs, operation, computed result or invalid reason, and assistance level. Keep arithmetic in systems/crafting.py. Separate preview, committed attempt and presentation. Ignore repeated Enter or double-click on an unchanged failed selection. Closing and reopening the tray must retain the slot's support state.
3. Count a new valid miss exactly once, keep the stones and show the difference in place. A second distinct miss offers manipulation. A third offers a guided example using available stones. Invalid order, non-exact division and incomplete input get specific guidance without a mastery penalty. Clear support on a new slot or profile.

**Pass** — simulate 0, 2, 10 and 50 charge, two and eight items, repeated and distinct misses, dismissal and timeout. No exception, lost charge or world change. Correcting the answer consumes only selected items and advances once. Test negative subtraction, division by zero, remainder, repeated equal stones and a future-slot match.

### 02 · Make a world resumable | P0

**Touch** systems/save.py, main.py load/save and spawn paths, player/inventory.py, ui/menu.py. Add tests/test_resume.py and tests/test_supply.py.

* Introduce a versioned local profile per child, selected by picture and optional nickname. Use stable IDs for filenames. A profile owns its unlocks, skill history, home decorations, active biome and each biome's cursor, blueprint, placed parts, bag and field. Save stable tile coordinates, item IDs, values and challenge metadata. Keep transient animation and sound out of saves.
* Import version 2 into a separate profile once, leaving the original untouched. Keep existing unlocks, score, inventory and completed IDs. Map known progress only to the saved operation. When historical evidence is missing, use a short supported calibration. Restore blueprint and inventory before spawning. Validate positions and supply before accepting input.
* Write a temporary file in the same directory, validate and atomically replace, retaining a last-good backup. Save after a committed part, unlock and profile switch, and on quit from any active state. Resume at a safe playable boundary. Handle corruption and disk errors visibly without silently starting over.
* For each active slot, enumerate legal ordered combinations using distinct item IDs and the actual evaluator. Include bag plus reachable floor tiles, respecting allowed arity. Check floor reachability by flood fill from the player. Reserve a valid pair before distractors. Repair only missing supply. Offer a direct swap when full, and place drops on free reachable tiles. Keep unrelated stones stable after solves. Hints must refer to an actual solution or point to a reachable missing piece.

**Pass** — round-trip two separate profiles and a legacy fixture. Quit during play, pause, crafting, success and retry. Verify no duplicate rewards, lost parts or cross-profile changes. Test target 5 with only 3s, 4s and 5s, duplicate 1s for target 2, full bag, wall drop and corrupted save. For each operation and tier, run 100 seeded generation/solve/reload sequences. Assert a reachable solution after every change and print failing seeds.

### 03 · Tie progression to demonstrated skills | P0 for unlocks, P1 for tuning

**Touch** systems/difficulty.py, systems/blueprint.py, systems/portal.py, world/biomes.py and main.py. Add tests/test_progression.py. Fix the unlock bypass before changing balance.

* Unlock only the immediate successor of the biome just qualified. Replay grants cosmetic variants. Repeating addition never opens multiplication. Finishing division opens a celebration and free build. Portal proximity shows a prompt. Require explicit confirmation to leave, allow voluntary return home and preserve the active project.
* Store evidence by profile, operation and skill. A slot freezes its skill, tier, operand bounds, permitted arity and target when issued. Generate a legal equation first and derive its target. Validate all accepted solutions against the skill rules for mastery. Creative alternatives can still build. Retire duplicate range tables. Never substitute a random pair that misses its target.
* Use two stones initially. Longer chains are optional after the child understands order. An independent probe shows a goal and stones but hides the live numeric result until commitment. Practice keeps the live preview and manipulatives. After a hint, honor the build and offer a different independent example later.

| Operation | Introduce | Develop | Transfer challenge |
|---|---|---|---|
| Addition | Count and join within 5, then 10 | Make ten, then cross ten within 20 | Fill 8 + □ = 13, then find another split |
| Subtraction | Remove within 10 | Find the difference, then cross ten | Choose the starting amount for □ − 4 = 9 |
| Multiplication | Equal groups of 2, 5 and 10 | Arrays, doubles and related facts to 12 × 12 | Make 12 with two different rectangles |
| Division | Share exact small totals | Relate sharing to known products | Distinguish 12 shared among 3 from groups of 3 |

**Initial tuning hypothesis** — offer a picture-led starter or a short placement path. A child new to counting can stay in addition indefinitely with new projects. Track the most recent six distinct, unassisted first attempts for the active skill, including misses. Normalize commutative reversals. Require five successes, including a changed representation, to advance at the next part. Two misses in the last three invite easier practice. Recheck a familiar skill after three intervening parts and next visit. Never use speed for promotion. Keep help available. A skipped probe supplies no evidence.

For the first release, completing the bridge and meeting the addition-within-ten criterion opens subtraction. Later gates require a completed local project plus equivalent evidence for subtraction within ten, then equal groups of 2, 5 and 10. Show both conditions as pictured milestones. Higher ranges remain optional in earlier worlds. Retire the tier-weighted charge as an unlock rule. Preserve already earned access.

**Pass** — test six repeats of one fact, reversed addends, six guided solves, five of six with and without transfer, mistakes between successes, two visits, profile isolation and replay of each gate. Neither an easy carried-over slot nor a live-preview match inflates independent performance. Check product ceilings and exact division. Use a new short probe at the next visit to distinguish retention from immediate success.

### 04 · Build the first three minutes | P1

**Touch** world/biomes.py, world/entities.py, world/tilemap.py, systems/blueprint.py, ui/hud.py, ui/blueprint_ui.py, ui/crafting_ui.py and main.py. Introduce a small project-state module and a construction renderer. Keep progression logic out of drawing code.

| Beat | Player input | Visible consequence |
|---|---|---|
| Arrival | Pick an avatar, then follow animated arrow keys | A stranded little lantern beetle blinks across a stream. Three outlined bridge sections show the goal. |
| First success | Walk over 1 and 2, approach the workbench, press Space | The tray shows one dot and two dots. Joining them fills a three-unit outline. The first plank lands and the beetle hops closer. |
| Real choice | Make 5 from 1, 2, 3 and 4 | Both 1 + 4 and 2 + 3 work. A miss leaves the chosen lengths against the outline so the gap or overhang is visible. |
| Transfer | Finish 2 + □ = 4 using a second 2 among 1, 2 and 3 | The missing post snaps in. Count this as evidence only if independent. Offer dots on request. |
| Payoff | Walk over the completed bridge and choose a pennant | Collision changes, the beetle follows, the pennant stays on the bridge. A home diorama gains the crossing. |
| Replay | Choose a little dock or a lookout | Reuse the same part system with new decompositions. Save immediately. A short session can end here. |

These are proposed beats, not timed gates. Give advanced starters a harder version such as spanning 13 with 8 and 5. Include a short route back and a skip for returning players. Do not require six assessment problems before the first celebration.

**Pass** — no route around the broken bridge, no stranding on completion or reload. Both solutions to 5 advance. The player can walk across, leave, return and see the same pennant. Completed geometry comes from saved state. The tutorial runs from profile selection to payoff with keyboard alone and with mouse-assisted crafting.

### 05 · Establish the visual and sound direction | P1, develop alongside 04

**Art brief** — warm miniature woodland workshop at dusk. Blue-green water against honey-colored timber. Quiet grass with detail at the banks. Bright cream number faces with dark ink, cyan for selection, gold for the current destination. Use shape and outline in addition to hue. Give the beetle two expressive antennae and a pulsing lantern. Make the workshop a recognizable roofed silhouette with a swinging tool sign. Use original artwork.

* Keep the 32-pixel grid and 800 × 600 baseline. Start with a 28-pixel hero silhouette, strong outline and contact shadow. Reserve a clear play area above the inventory. Keep objectives away from spawn tiles, portal names outside the door sprite and important prompts inside the viewport. Test integer scaling and letterboxing. Map pointer coordinates back to logical pixels.
* Replace the central modal with a compact tray that leaves the worksite visible. Put the target, selected lengths and Build action together. Aim for 24-pixel primary numerals and 18-pixel instructions. Test three-digit blocks and glyph coverage for ×, ÷ and minus. Draw icons directly or bundle a licensed font with verified glyphs. Support arrow focus, Space to select, Enter to build and Escape to return. Retain clicks.
* Prototype a 120 ms pickup, 300 ms stone merge and 450 ms placement with a small dust puff. Let the player move as soon as placement commits. Reserve the camera reveal and musical resolution for the completed project. Use short ascending wood tones, a gentle hollow tap on mismatch and optional spoken numbers. Provide mute, reduced motion and a replayable instruction. No full-screen red flash.
* First art batch covers river edges, bridge ghost and three placed states, two pennants, beetle idle/hop/follow, workshop, hero walk, numbered stones, dot faces and tray. Review one in-engine still before animating variants. Avoid commissioning later biome sets until the first project passes playtesting.

**Pass** — capture arrival, full inventory, invalid input, guided retry, success and restored bridge at native and scaled sizes. Verify no clipped text or missing symbols, no hidden required objects and recognizable focus in grayscale. Play with sound off and reduced motion. Listen on the target computer before signing off.

### 06 · Test with the children, then expand | release gate

Run short individual sessions without sibling coaching. Begin with “Show me what you think you can do here.” Observe silently until help is requested. Record prompts, time to first intentional pair, wrong turns, recovery and voluntary replay. Ask “How did you know those would fit?” and “What changed when you built it?” Accept pointing or arranging stones. Stop if the child wants to stop.

| Question | Initial decision rule | If it fails |
|---|---|---|
| Is the first action readable? | Each child moves unaided within 15 seconds and builds a first part within 90 seconds. | Revise signposting and controls before adding dialogue. |
| Is a miss useful? | After a miss the child can change strategy or request help without an adult. | Show the gap and simplify the tray. |
| Is construction rewarding? | Child notices the change, crosses and can show what they built. Offer a free choice to stop or continue. | Improve placement, consequence or choice. Do not add a compulsory reward loop. |
| Did the idea transfer? | Try three fresh, comparable examples before play and three next visit with physical objects. Record independent, assisted and skipped separately. | If success depends on preview, add more guided representations and fewer repeated trials. |

These family sessions guide design. They cannot establish general learning efficacy. Keep observations local and optional. Recheck each child separately after revisions. Expand one world at a time using the physical verbs in the audit, starting with the cave lift. Require the same safety, persistence, independent reasoning and visible payoff checks for each.

## Handoff checklist

Run `python -m unittest discover -s tests -v` once the suite exists, then `python main.py` for a manual pass. Report actual results separately from proposed targets. Keep the original save intact. No ticket is complete on screenshots alone. The first agent should start at **01** with the zero-charge crash regression.
