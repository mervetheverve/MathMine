# MathMine | Design and engineering review

16 December 2026 · Baseline `1c619b2` · Windows, Python 3.13, Pygame 2.6.1

**Decision — keep the number hunt and rebuild the first construction project before adding content.** The best moment is spotting two stones on the ground and realizing they belong together. The biggest disappointment is combining them for a house and never seeing a house. Spend the next milestone making one bridge worth finishing.

**Player promise** — “I figured out how to get across the river. Come see what I built.”

[Implementation plan and acceptance tests](Implementation-Plan.md) · [Six frames from the first session](first-play.png) · [Four playable worlds](worlds.png)

## Basis for the review

I read the original MathCraft design specification, project notes and current Python implementation. The specification says “math IS the game action.” I used that as the central design test. The project notes target an eight or nine year old. I also evaluated a younger player who may count objects but cannot comfortably read instructions. Those are design assumptions. Neither child has playtested this review.

I ran the game headlessly with dummy video and audio, inspected rendered frames, simulated arrow input, and exercised pickup, station clicks, submissions, transitions, temporary saves and reloads. I repositioned the player for targeted interactions, loaded later maps directly and supplied valid pairs from spawned blocks for portal tests. These runs establish behavior, not human completion times, audio quality, enjoyment or learning gains. “Pass”, “partial” and “fail” below are design judgments against explicit criteria.

| Criterion | Verdict | Evidence and release standard |
|---|---|---|
| First action | Partial | A bright door attracts attention. A new player should learn how to move and act without a parent reading controls. |
| Meaningful math | Partial | Planning a pair is powerful. The live result also lets a player search until the displayed numbers match. Include independent prediction and transfer. |
| Recovery | Fail | Three misses can terminate play. Every error should reveal a useful next action. |
| Fair progression | Fail | Replaying addition bypasses subtraction. Difficulty should follow demonstrated skill across visits. |
| Agency and payoff | Fail | The blueprint advances automatically. The player should see, use and revisit a creation they chose. |
| Readability and art | Partial | Strong goal banner and distinct palettes. The environment competes with small interactive objects. Make the player, objective and next action legible at a glance. |
| Continuity | Fail | One shared save, incomplete exit coverage and mismatched blocks after resume. Each child needs a reliable return point. |

## Walkthrough from a child's perspective

Read the captures left to right in each row. The fourth frame shows a possible selection. I changed it to 1 + 2 before submitting the success shown in frame five.

![Title and hub, number hunt and station, then correct feedback and the next target](first-play.png)

1. **Opening the game.** “Explore. Collect. Craft. Build!” establishes verbs, but a lone menu gives me no glimpse of what I can make. New Game is above Continue even when progress exists. Open on my miniature settlement, my avatar and my unfinished project. Give siblings distinct picture slots. Keep destructive reset behind a parent action.
2. **Finding the adventure.** I am a tiny figure in a gray room with three locked doors and one teal door marked ENTER. The word suggests a key, but moving close triggers travel. Names are cramped and clipped. Start the first child at a broken crossing with a friendly creature waiting on the far bank. Save the hub for my triumphant return. Teach arrows with a moving footprint and show one consistent interaction key.
3. **Planning the pickup.** “Make 3” is the strongest piece of interface design. I can plan 1 + 2 before walking. My actual field contained eight 1s among eleven stones. A noisy green surface, gray cubes and a small brown plus sign make the workshop easy to miss. Show a small, deliberate set around the path, with dots beside digits for beginners. Put the operation beside the goal.
4. **Learning what fits.** I collect by touching stones. My eight slots can fill silently. D drops only the last item and can put it inside a wall. Entering the station with fewer than two stones rerolls the field, disrupting a route I just planned. Let me swap a chosen item, preserve useful stones, and point to a missing partner before I walk back.
5. **Making a choice.** I switch from arrows to mouse, click blocks, read the result, then press Enter. The only available operation looks like another button. In the captured house, 1 + 5 makes the future roof's 6, but only wall 3 counts. Keep one clear active part. Say “6 fits the roof. Our wall needs 3.” Provide a way to pin the pair for later. Make the equation itself the interaction and call the action “Build wall.”
6. **Getting stuck.** The first miss flashes red. The second creates a hint stone in the world behind the overlay. The third can display “Portal energy lost! (-0)” and crash. An invalid subtraction or uneven division instead shows “???” with no explanation. Coach inside the tray. For 2 − 5, show two objects, try to remove five and offer “Swap.” For 7 ÷ 2, show two equal groups and the leftover.
7. **Solving it.** My 1 + 2 produced a green “Correct!” panel while the banner already asked for 2. The reward obscures the scene, the icon rendered as a box on this system, and the stone locations changed. Hold the old goal until the two stones visibly become one three-unit plank. Keep control soon after contact. The new goal should arrive after I see the change.
8. **Finishing something.** The house goes into a list, awards 50 bonus points, plays a sound and immediately yields another blueprint. No house appears. The first completion should change how I move through the level. Crossing my own bridge and seeing a creature follow me home is a stronger reason to play again than a higher score.
9. **Going farther.** The exit meter is easiest to inspect near the exit. In one controlled run I reached 100% after 14 correct submissions, one part into a windmill. Leaving automatically discards that active build. Let players finish, choose their destination and resume unfinished work. Give each operation a different physical purpose.
10. **Coming back tomorrow.** I want to show someone what I made. Restore the scene, a friendly reminder of the next part and one familiar challenge. Preserve the child's chosen colors and companion. A second child should immediately recognize which world belongs to them.

## Why four maps currently feel like one

![Addition, subtraction, multiplication and division at spawn](worlds.png)

The terrain and layouts vary, but the repeated islands of obstacles, cubic stones and single operator crate communicate the same task. Keep the overhead pixel art. Give each place a silhouette, motion and mathematical verb.

| World | Visual anchor | The math changes the scene |
|---|---|---|
| Stacklands | Turquoise river, golden timber, fluttering pennants | Join lengths to span gaps. Two different decompositions can build matching rails. |
| Crumble Caves | Backlit amber crystal elevator | Remove ballast until the lift stops at the desired mark. Show what remains. |
| Factor Forest | Giant seedpods and a canopy garden | Plant equal rows. Rotate a 3 × 4 bed to see 4 × 3. |
| Dividing Desert | Blue oasis with branching channels | Share water equally. Show the amount per basin and any leftover before retrying. |

## Engineering evidence and reproduction notes

| Priority | Reproduction or inspection | Cause and consequence |
|---|---|---|
| P0 | Fresh Stacklands, target 3, select 1 and 5, submit unchanged three times, let feedback expire. Reproduced IndexError in main.py line 639. | `_apply_wrong_penalty` loads hub, caller forces FEEDBACK, `FeedbackUI.update` clears feedback before `Game._update` reads it. With two items retained, hub executes `ops[0]` on an empty list. |
| P0 | Fill the addition portal, return, choose addition again and repeat. Each controlled run took 14 solves. Factor Forest unlocked with zero subtraction. | `_unlock_next_biome` chooses the first locked entry globally. Both portal handlers recreate AdaptiveDifficulty. Revisit starts at tier one. |
| P0 | Save an empty bag with target 5. One Continue produced 3,4,3,4,5,5,4,3,4,5,3. Minimum two-stone sum is 6. | `continue_game` calls `load_biome` and spawns for a throwaway blueprint before restoring saved slots. A station reroll can rescue this case. Closing during crafting, feedback or pause also skips the QUIT save. |
| P1 | Submit two wrong answers and inspect confidence. Even after the third, total incorrect remained zero. | `_handle_crafting_event` never calls `record_incorrect`. Wrong-answer branches in `systems/feedback.py` are bypassed. Hint generation samples a fresh pair without checking availability. |
| P1 | Inspect tier after the third success of a four-part starting house. The last target is still from tier one. | Targets are sampled in batches. Scoring, respawn and confidence use the live tier. A tier-three run even credited target 5. Multiplication samples factors without enforcing product caps, allowing 15 × 15 despite the tier-five cap of 144. |
| P1 | Finish the house and inspect the next frame and save. | `_load_next_blueprint` increments a shared cursor before selection. `completed_blueprints` stores IDs only. No construction renderer exists in `Game._draw`. Cursor and world blocks are absent from save version 2. |
| P2 | Compare Windows renders with the design notes. | `ui/menu.py` says MathCraft Phase 1. `project_state.md` proposes worlds already present. `settings.TIER_RANGES` differs from active generator tables. Future work should use current executable behavior as the baseline. |

**Recommendation** — fund one polished, replayable crossing. If the children cannot explain their choice or do not care to cross it again, revise that interaction before producing four sets of art.

## Follow-up review · Lantern Crossing, Kingdom & Classic status (16 December 2026)

Reviewed the live codebase (`lantern/`, `main.py`, `systems/`, `ui/`), ran the 15-test suite, inspected rendered frames, and cross-checked [Implementation-Plan.md](Implementation-Plan.md), [Handoff.md](../art-direction/Handoff.md), [Lantern-Kingdom.md](../art-direction/Lantern-Kingdom.md) and [Campaign-Plan.md](../Campaign-Plan.md).

### Scope drift before validation

The original audit recommended keeping the number hunt, polishing one bridge crossing, resolving the P0 safety/save/progression issues, and playtesting with the children before creating additional worlds. Instead, the project currently holds three divergent playable modes plus a fourth proposed rewrite, while per-child save profiles and child playtesting remain undone:

* **Lantern Crossing** ([lantern/scene.py](../../lantern/scene.py)) — Strong, cohesive vertical slice matching the audit's core design.
* **Lantern Kingdom** ([lantern/kingdom.py](../../lantern/kingdom.py)) — Visually rich courtyard, but mechanically reverted to a 6-question multiple-choice quiz and already marked as an archived/retired campaign target in [Lantern-Kingdom.md](../art-direction/Lantern-Kingdom.md#L3).
* **Classic Mode** ([main.py](../../main.py)) — Patched only for the 3-miss crash and quit-save; most P0/P1 audit findings remain open.
* **The night the river rose** ([Campaign-Plan.md](../Campaign-Plan.md)) — Proposes a 16-build, 4-world rescue campaign before the Crossing has been playtested with the children or isolated per-child saves exist.
* **Packaged installer** — `releases/MathMine-Setup.exe` (referenced in [README.md](../../README.md#L7)) still predates Handoff Entry 05 repairs and Entry 06 Kingdom.

### Live bugs and gameplay friction in `lantern/`

All 15 automated tests pass (`python -B -m unittest discover -s tests -v`), but code inspection and live captures reveal six issues:

1. **Number keys select by position instead of value.** In [lantern/play.py](../../lantern/play.py#L283-L284), keys `1–4` index `self.choices` (pickup order, e.g. `[2, 1, 3, 4]` in [live-miss.png](../art-direction/live-miss.png)), so pressing `1` selects stone `2` and pressing `2` selects stone `1`. In [lantern/kingdom.py](../../lantern/kingdom.py#L203-L204), keys `1–3` index screen positions: on `"Plant 6 seeds"` with choices `(3, 4, 5)`, pressing `3` picks `5` and pressing `4` does nothing.
2. **Hidden undo-penalty trap in Lantern Kingdom.** [lantern/kingdom.py](../../lantern/kingdom.py#L146-L168) persists `misses[site]` when closing/reopening a puzzle or reloading, while `self.failed` resets to `None`. Because [lantern/court_art.py](../../lantern/court_art.py#L415-L432) only shows `"Next miss undoes a step"` when `c.failed is not None`, reopening a site hides the warning and re-enables the previously disabled wrong button—clicking it again immediately unbuilds stage 1 with no warning.
3. **Slippery keyboard movement and silent click routing in Kingdom.** In [lantern/kingdom.py](../../lantern/kingdom.py#L246-L250), arrow keys set `destination` 80 px ahead, causing the character to glide ~340 ms after key release. Clicking the locked central stone arch ([lantern/kingdom.py](../../lantern/kingdom.py#L237-L238)) silently routes the player to `self.next_site` (Treehouse or Watermill) instead of indicating the castle is locked.
4. **Deck repair visual counting mismatch and stale HUD prompt.** In [live-repair-deck.png](../art-direction/live-repair-deck.png), the tray asks `2 + ? = 3` (`Make 3`), whereas the bridge displays **four** identical-looking wooden deck sections (2 permanent bank abutments + 2 built spans) and 1 dashed gap—so counting boards on the bridge reads `4 + 1 = 5`. (By contrast, [live-repair-rope.png](../art-direction/live-repair-rope.png) matches visually because all 5 rope spans are counted.) Also, pressing `Escape` during Crossing repair returns to `field`, where [lantern/play.py](../../lantern/play.py#L204) still prompts `Build the rope` instead of `Repair`.
5. **Kingdom mechanical regression vs. "math IS the game action".** Kingdom replaces stone planning, multi-solution splits, and physical traversal with 6 hardcoded 3-choice buttons (4 addition, 2 subtraction, 0 multiplication/division), reveals the full counting-dot answer upfront on try 1 ([drops.png](../art-direction/drops.png)), and draws a flat procedural wheel over the painted flowers and steps ([egg.png](../art-direction/egg.png)).
6. **Penalty philosophy contradiction.** Handoff Entry 05 reintroduced piece-loosening rollbacks despite Ticket 01 specifying coaching without punitive rollback. Crossing's repair is gentle and capped, whereas Kingdom's rollback forces replaying an entire completed prior stage.

### Updated Classic mode audit scorecard (`main.py`)

| Audit item | Status | Live evidence |
|---|---|---|
| P0 · 3-miss crash | Fixed | Replaced with slot-reopening repair in [systems/blueprint.py](../../systems/blueprint.py#L25-L35) and feedback-expiry guard in [main.py](../../main.py#L594-L605). |
| P0 · Biome unlock bypass & difficulty wipe | Unfixed | `_unlock_next_biome()` ([main.py](../../main.py#L328-L333)) still unlocks the next locked biome globally (replaying addition still unlocks multiplication/division). Portal transitions ([main.py](../../main.py#L628), [main.py](../../main.py#L645)) still reset `AdaptiveDifficulty()`. |
| P0 · Unsolvable spawns & saves | Partially fixed | Quit-save works outside `TITLE` ([main.py](../../main.py#L416)), and `saves/lantern.json` uses atomic replace. However, `saves/save.json` is non-atomic ([systems/save.py](../../systems/save.py#L16)), neither mode has per-child profiles, and `continue_game()` ([main.py](../../main.py#L367-L377)) still does not save/restore world blocks or `blueprint_index`. |
| P1 · `record_incorrect` & coaching dead | Unfixed | `difficulty.record_incorrect()` is never called in [main.py](../../main.py). Wrong-answer branches in [systems/feedback.py](../../systems/feedback.py#L26-L50) remain dead code; invalid subtraction/division `???` is unexplained and silently ignored on Submit ([main.py](../../main.py#L526)). |
| P1 · Multiplication cap & fallback bug | Unfixed | [systems/difficulty.py](../../systems/difficulty.py#L103-L108) ignores the tier product cap (`15 × 15 = 225` vs. cap `144`), and the fallback ([systems/difficulty.py](../../systems/difficulty.py#L155-L157)) can return a random pair whose product does not equal `target`. |
| P1 · Hint stone, wall drops & no renderer | Unfixed | `_show_hint_stone()` ([main.py](../../main.py#L291)) still invents unavailable pairs; `_drop_last_block()` ([main.py](../../main.py#L322)) can drop blocks into walls; no completed-blueprint renderer exists. |
| New UI regression · Overlapping text | New bug | In [ui/crafting_ui.py](../../ui/crafting_ui.py#L184-L189), miss-advice text draws at `panel_y + 78` and overlaps `"Your Blocks:"` at `panel_y + 85`. |

### Recommended next priority order

1. **Quick polish on the live Lantern build** — map number keys by displayed value rather than index, fix Kingdom's hidden miss-warning and 80 px arrow glide (if keeping Kingdom as a showcase), and visually distinguish permanent bank abutments from the 3 buildable spans during Crossing Deck Repair.
2. **Add 2-slot picture profiles** — isolate siblings' checkpoints before expanding content.
3. **Run one child playtest session on Crossing** before committing to the 4-world campaign, and make an explicit keep-or-retire decision on Classic Mode (fixing its P0 unlock/difficulty/multiplication bugs and `crafting_ui.py` text overlap if kept).

### Update · After profiles & Classic Tickets 01–03 (16 December 2026)

Per-child profiles ([systems/profiles.py](../../systems/profiles.py), [ui/profile_ui.py](../../ui/profile_ui.py)) and Classic Tickets 01–03 ([systems/progress.py](../../systems/progress.py), [systems/supply.py](../../systems/supply.py), atomic saves with backup, coaching without penalty, confirmed portals, sequential unlocks, 46/46 tests passing) are now implemented. The `lantern/` items above (value-mapped number keys, Kingdom hidden undo warning & 80 px glide, Deck Repair visual) remain open before the child playtest.
