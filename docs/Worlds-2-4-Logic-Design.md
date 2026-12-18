# MathMine | Worlds 2–4 Logic & Architecture Design

> **This is the single source of truth for Worlds 2 to 4.** Gabe, 18 December 2026: "always work from a single document … don't stray from it." Everyone working on MathMine (Claude, Chat, Gemini, any new session) designs, builds and draws from this file. If something here is wrong or missing, change this file first and tell Gabe, then build. Do not keep a second plan anywhere else. Read [World-Lessons.md](World-Lessons.md) alongside it. Do not start a world until Gabe says go.

17 December 2026 · Baseline `b8d84a1` (branch `claude/project-thread-ns1c6s`) · Companion to [Campaign-Plan.md](Campaign-Plan.md) and [MathMine-Audit.md](audit-2026-12-16/MathMine-Audit.md)

**References:** [Campaign Plan](Campaign-Plan.md) · [Audit & World 1 Review](audit-2026-12-16/MathMine-Audit.md) · [Visual Production Handoff](art-direction/Handoff.md)

**Before starting World 2**, read the [engine review](#engine-review-before-world-2) for five reproducible World 1 issues and a proposed smaller first milestone.

## Purpose & Agent Boundaries

This document specifies the shared engine primitives, operation-native math manipulatives, task graphs, scaling rules, layout contracts, and state-to-art interfaces for **World 2 (Crystal Caverns)**, **World 3 (The Sky Islands)**, and **World 4 (Dragon Mountain)**.

- **Logic & state modules (`lantern/*.py`)** own tasks, math generation, difficulty scaling, hitboxes, world positions, layout envelopes, timing (`self.now` / `self.age` in ms), and atomic saves.
- **Art modules (`lantern/*_art.py`)** only read the exposed state attributes documented in each world's handoff contract and render at `800 × 600` (with a reduced-motion branch when `g.reduced` is `True`).
- **Rule from World 1:** Prove each world's logic, branching, and layout bounds in simple shapes and pass the automated invariant suite **before** the art chat swaps in finished sprites.

---

## 0. Binding rules from World 1 (added 18 December 2026, approved by Gabe)

These come from Gabe's playtests of World 1 and override anything below that disagrees.

1. **Every distance and repeated action is a problem.** Docking pulls, stair climbs, lift rides, glider flights, escort walks and crank turns are sums in the world's operation. "Play between problems" is the physical payoff after a sum, never a free walk or flight with no math. Aim for 8 to 10 problems per world.
2. **Physically possible machines.** Each action has one visible reason, and failures look like the real thing would. Nothing passes through moving parts.
3. **Pick a number first, then see it happen.** In every manipulative the child chooses numbers (piles or chips), and the scene acts only when the button is pressed. Remaining amounts are never left visible to count down to while choosing. Totals show only after a test.
4. **Numbers vary.** No quantity is fixed by the story, with one exception Gabe approved on 18 December 2026: the **three castle windows, three nursery rooms and six crested boxes** stay the same every game as story landmarks. Everything else (stones per box, heater quotas, every operand) varies. Each playthrough picks its amounts from the variant and level, and carries them consistently from world to world (the stones, boxes and rooms that World 2 produces are the ones World 3 and 4 use).
5. **No one-click answers, never easier at higher levels, no repeat of the sum just before** (as in World 1's `harder()`).
6. **Every problem shows its equation from the start**, in the world's own symbol. A new symbol (×, ÷) is introduced in words first ("2 rows of 5") and appears beside a number only once it has been taught.
7. **The place that needs something blinks; every wrong try gets a red banner and a mark on the scene.**

---

## Engine review before World 2

**17 December 2026 · Reviewed `b3d38ab` · Recommendations for Gabe.** The approved rules above stand. My recommendation is to hold full-world production. First make a child's answer mean the same thing before and after a restart, then prove the engine on one cave gate. Keep the existing movement, hints, physical consequences and atomic file replacement. A new engine or a conversion of every World 1 site would add work without proving the next puzzle is fun.

### What the current game teaches us

The mill's best moment is a failed test. With two boards in a five-board channel, the water misses the wheel and the banner says “3 boards too short!” The child can see why. Keep that pairing. The weakness comes **before** the test. Selecting 2 and 3 already fills every gap. A child can watch for the last blinking space to disappear. Selecting all six piles sends the channel off the right edge and removes the written goal from the bottom bar. Keep the target visible, put tentative choices in the tray, and show excess parts in a bounded overflow area after Test.

The [full-route test](../tests/test_numbers.py) counts 22 problems after the bridge. Eighteen use the same pile picker. The two rail equations share one submission. For the next worlds, count **one independent prediction per Test**, regardless of taps, rows, animations or retries. Give each machine a different decision. Changing the artwork on eight versions of “how many do I remove?” will repeat the mill's weakest feature.

### Fix these in World 1 first

**Done 18 December 2026** (Gabe approved): all five are fixed, with one regression test each in `tests/test_engine_review.py`.

The existing 125 tests passed at review start. I also drove the crossing through the ferry with temporary saves in all three variants, inspected rendered frames and compared uninterrupted and resumed play. These are reproducible engine findings. The pacing recommendation still needs a child playtest.

| Priority | Reproduction and observed result | Regression test to require |
|---|---|---|
| P0 · First exposure | Restart on entering the mill, then solve everything correctly. The first ferry hull needs **9, 9, 9** boards by variant instead of **16, 15, 14** without restart. Addition reaches level 3 either way. [Scene.restore](../lantern/scene.py) restores every site. [Piles.restore_piles](../lantern/piles.py) reads the unseen job and `pick()` freezes level 0. Drawing also writes levels through that getter. | Only opening a playable problem may assign it. Compare the full sequence of prompts, choices and levels with reloads at every boundary. Assert that drawing zero, one or many frames leaves the saved state identical. |
| P0 · Retry | At level 2, variant 0, submit 2 for the five-board channel. Reload, submit the unchanged 2, then correct it. The level falls to 1. The selection and miss survive, but `last_try` does not. | Persist the last graded answer in a canonical form. An unchanged retry restores the explanation and counts once, even after reload or switching tasks. Two different misses on this problem still lower the level once on solve. |
| P0 · Commit | From the initial mill position press 2, Space, then 3 before arrival. The five-board task passes on the first try. [Site.travel](../lantern/site.py) grades the later selection when the hero arrives. | Capture the task and choice on Test. Ignore edits and repeated Test until the result, or explicitly cancel without grading. Verify mouse, keyboard, pause and reduced motion all produce one identical outcome. |
| P0 · Impossible hint | In variant 0, test 1 + 3 for five boards. The banner correctly reports one missing. [The guide](../lantern/site_art.py) says “Add one of these” and highlights 2, 4, 6 and 7. Every one overshoots. | Check whether any combination of unused piles can fill the gap. If none can, prompt “Swap a pile” and indicate how to undo. Check every partial selection for a valid next move without revealing the answer. |
| P1 · Route | A synthetic checkpoint with a completed crossing, `site="ferry"` and untouched mill and homes opens the ferry. Normal forward play did not cause this. | Apply the same prerequisites on entry and restore. Migrate known older saves first. Preserve the original if a checkpoint is inconsistent. Never infer rescued people from the current screen. |

**Why the art boundary matters.** In the in-progress art pass reviewed the same day, [towline](../lantern/mill_art.py) called `job_at(TOWLINE)` while drawing the first channel. After two correct answers the rope target was **7, 7, 7** with rendering and **9, 10, 9** without it. Both runs earned level 1. Draw a generic broken rope until the task opens. Fix the shared getter too, so the next artist cannot accidentally change the math.

### Smallest shared engine worth building

1. **Open once.** Give each question a stable ID such as `caverns.gate.divert`. Save its operation, level, operands, unknown, choice order and draft. A display string or a whole Python `Job` is a fragile key. Keep the last presented equation per operation so branch order, replay and reload have explicit tests. Returning to an open problem must preserve it.
2. **Grade once.** One code path owns the submitted choice, miss history, help used, skill update and completed flag. Save the result before the payoff. Reload into a stable result or the next open task. Animation callbacks never grant progress. The beetle pointing to the machine is free. If a worked example reveals the answer, let the rescue stand and check independent understanding on a fresh problem before advancing difficulty.
3. **Draw from state.** [Scene](../lantern/scene.py), [Painter](../lantern/art.py) and [overlay](../lantern/play.py) each have a site list. Validate all three together. Keep shared characters and props in a common art module. Importing a character from another level can break startup when that level changes. Smoke-test entry, pause, wrong answer, success, return and resume for each site with both motion settings.
4. **Keep branching small.** Use prerequisite sets, explicit completion and one selected task. Test both house orders and a mid-task switch. Reject unknown IDs, cycles, unreachable tasks and a locked active task. A finished site has no active puzzle. Defer refactoring linear sites until a second use case needs it.

### Decide before producing levels or art

| Design conflict | Recommended resolution |
|---|---|
| Rule 3 versus live previews in §§1, 3 and 4 | At every level show countable starting objects, the goal and an editable choice. At beginner levels offer grouping marks or a separate practice tray. Only Test changes the machine. A wrong test shows both quantities until the next edit. Keep the goal visible alongside the result. |
| Rule 5 versus number chips and larger answers | A direct prediction followed by Test is valid. A single pile that completes a composition is a shortcut. Support 0 and multi-digit answers by mouse and keyboard, including 10, 12 and 25. Test clear, undo and out-of-range input. A key limited to 1–9 cannot express the largest wing. |
| Rule 4 versus fixed cargo and three skyline windows (**decided 18 Dec: windows, rooms and boxes stay fixed; see rule 4**) | Choose quantities once per run. With one pair per room, `boxes = eggs = 2 × rooms` and `stones = boxes × stones_per_box`. Derive heater quotas, escort tasks, art and completion from them. Later skill changes cannot resize the shipment. Rule 4 currently requires the skyline and room count to vary together. Keeping three rooms and six boxes would require Gabe's approval for an exception. |
| Rule 5 versus the level 3 cave examples | Pump and lift both specify `16 − ? = 7`. Give each task alternate facts and compare against the actual preceding prompt, including travel. Define difficulty by the operation, such as crossing ten in subtraction, and test every variant. A bigger starting number alone is insufficient. |
| Rule 1 versus travel and completion | The cave table has three builds plus three named measured actions, leaving two decisions short of eight. Sky's diagram calls flights free while its table grades gusts. The mountain's escorts have no miss behavior. List each independent question, prerequisite, wrong result and saved payoff before drawing. Count a flight once, then let the child steer it without another quiz. |

### First playtest and stop condition

After the World 1 fixes and the opening in §4b, start with **the overflow gate** in simple shapes when authorized. Keep `10 − ? = 4` on screen. Try 5 and show five streams diverted, four driving the wheel and one spilling. Try 7 and show only three reaching it. Try 6 and expose the shelf. The boat still needs mooring, so the gate cannot also award the mooring task.

Then reuse the same controls for a transfer question at the mooring. For example, “Nine rope marks are out. Reel in five. How many stay out?” This asks for the remainder instead of the amount removed. The rope moves only after Test. It is the second decision in the route, not an extra exit quiz.

**Proceed to the rest of the caves when** the five regression checks above pass, both questions survive a restart before and after Test, and each child can locate the problem, predict a change, recover from a miss and explain the second result in words or by pointing without adult coaching. Record where help was needed. If they watch for a highlight or guess until the machine moves, revise the interaction before adding tasks.

---

## 1. Shared Primitives to Build First (Before World 2)

World 1's audit ([MathMine-Audit.md](audit-2026-12-16/MathMine-Audit.md#follow-up-review--world-1-logic-gameplay--worlds-24-lessons-17-december-2026)) showed where `Site` and `Piles` strain once tasks branch or leave addition. Build these three shared modules first so Worlds 2–4 share clean foundations.

### A. Per-Operation `SkillBook` + Scaffolding Mode (`lantern/skill.py`)

Extract `Skill` out of [lantern/piles.py](../lantern/piles.py) into `lantern/skill.py` and wrap it in a `SkillBook` owned by [Scene](../lantern/scene.py):

- **Four independent tracks:** `skills = {'add': Skill(), 'sub': Skill(), 'mul': Skill(), 'div': Skill()}`. Mastering Level 3 Addition in World 1 must never start a child at Level 3 Subtraction on their first Crystal Caverns puzzle.
- **Backward-compatible save migration:** Older checkpoints with `"skill": {...}` restore into `skills['add']`, leaving `sub`, `mul`, and `div` at Level 0. New checkpoints write `"skills": {op: skill.record(), ...}`.
- **Two scaffolding modes driven by `skill.level`:**
  - **Level 0–1 (Concrete):** Manipulating objects updates the live visual preview immediately (easy counting, zero-friction entry).
  - **Level 2–3 (Predict & Commit):** The child adjusts the control/equation *without* live-filling the target slots, then presses Test to see the physical result. On any wrong commit, the concrete visual comparison appears immediately so recovery stays clear and frustration-free.
  - This prevents older players from brute-forcing puzzles by clicking until blinking gold disappears, while allowing story-locked quantities (e.g., 12 heatstones, 6 cradle boxes) to scale in cognitive challenge.

### B. Branching `TaskGraph` (`lantern/tasks.py`)

World 1's linear `Site.step = 0..last` broke as soon as `Homes` allowed choosing either house and `Boardwalk` needed sub-steps inside `PIP`. Worlds 3 and 4 are inherently branching (either pilot first; wing or cargo in either order; any nursery room order).

```python
class TaskDef(NamedTuple):
    id: str                  # save key & Skill.misses key (prevents slip leaks)
    prereqs: tuple[str, ...]
    spot: tuple[int, int]
    cause: tuple[int, int]
    hotspot: pg.Rect
```

`TaskSite(Site)` manages:
- `done: set[str]`, `active: str`, `levels: dict[str, int]`, `tries: dict[str, int]`.
- `available()` → all task IDs whose `prereqs <= done` and `id not in done`.
- `select_task(g, task_id)` → switches active task freely; resets only local transient selection and never alters `skill.misses` for other tasks.
- `restore(data)` → rejects corrupted saves where any `task_id in done` has an incomplete prerequisite (`not prereqs <= done`).
- Every miss and solve routes through `skill.slip(task_id)` and `skill.solved(task_id)` automatically.

### C. World Routing & Carried-Item Continuity (`lantern/scene.py`)

Register `caverns`, `sky`, and `mountain` in `Scene.sites`. World transitions remain strictly gated on completing the prior world:

- `ferry.DONE` → action button becomes **To the caves** (`caverns.enter(g)`), while top-left `RETURN` stays **Homes**.
- `caverns.DONE` → action button becomes **To the cliff dock** (`sky.enter(g)`).
- `sky.DONE` → action button becomes **To the castle** (`mountain.enter(g)`).
- `mountain.DONE` → **Fly home** triggers the valley flight finale and unlocks free-roam travel across all 4 worlds.
- **Zero-duplication rule:** Carried items (pump crank, 12 heatstones, 6 crested boxes, 2 keepers, 6 eggs) are derived purely from `world.done` / task flags—never stored as mutable inventory counts that reloads or revisits could duplicate or drop.

---

## 2. World 2 · Crystal Caverns (Subtraction)

**Modules:** `lantern/takeaway.py` (shared subtraction manipulative), `lantern/caverns.py` (state, hitboxes, timing, saves), `lantern/caverns_art.py` (rendering).

### Core Manipulative: `TakeAway` (`lantern/takeaway.py`)

Subtraction must look and feel like **taking away or diverting**, never like picking piles from an addition rack:

- Starts with `start` visible, countable items on screen (`start` streams, water marks, or counterweights).
- The child picks how many to take away as number piles or chips (or `1..9`, `Backspace`). Nothing on the scene moves until the button is pressed (rule 3), so the answer can't be found by counting down.
- **On test:** both sides show, **diverted/removed** (down the sinkhole, off the rack) and **remaining** (`start - taken`), with the gap or excess marked.
- **Equation bar:**
  - Before input: `10 − ? = 4` (shows start and target remaining).
  - While adjusting: `10 − [chip: taken]` (`= remaining` stays hidden until Test, so subtraction stays the child's job).
  - After a wrong Test: `10 − [chip: taken] = 6` + physical miss beat + red alert (`2 too many still reaching the pump!` or `2 too few — the wheel can't turn!`).
- **Layout contract at `TOP_LEVEL`:** Max `start = 16` items. Every countable item keeps `min(w, h) >= 14 px` at `800 × 600`; when `start > 12`, render in two clean rows or grouped 5-ticks so numbers and items never collide.

### Builds & State Machine (`lantern/caverns.py`)

| Task ID | Blocker & Manipulative | Level 0 (3 variants) | Scaling (`Level 1 → 3`, `sub` skill) | Miss Physics (zero penalty) | Physical Payoff |
|---|---|---|---|---|---|
| `gate` (**C1 · Overflow Gate**) | Ten streams flood the 4-slot pump wheel. Slide shutters to divert streams into the sinkhole so the **exact target** streams reach the pump. | v0: `10 − ? = 4` (`6`)<br>v1: `9 − ? = 4` (`5`)<br>v2: `10 − ? = 3` (`7`) | **L1:** `12 − ? = 5` / `11 − ? = 4`<br>**L2:** `14 − ? = 6` / `13 − ? = 5` (crosses 10)<br>**L3:** `16 − ? = 7` / `15 − ? = 8` (Predict mode: shutters glow until Test) | **Too few diverted:** the pump channel only carries the target streams; the extra spill over and flood the shelf where the hero must stand.<br>**Too many diverted:** too little water, the wheel barely turns and can't lift the pump. | Upper pool drains to pump shelf; river ferry moors; hero + millwright walk onto shelf; pump wheel turns, empty crank socket blinks. |
| `pump` (**C2 · Drain Pump**) | Fit the mill's crank between the wheel and the pump: it is the part that turns the wheel's spin into the pump's up-and-down stroke, so the wheel alone can't pump. Then choose how many marks to pump from the flooded gallery down to the sump line. | v0: `9 − ? = 2` (`7`)<br>v1: `8 − ? = 2` (`6`)<br>v2: `9 − ? = 3` (`6`) | **L1:** `11 − ? = 3` / `12 − ? = 4`<br>**L2:** `14 − ? = 5` / `15 − ? = 6`<br>**L3:** `16 − ? = 7` (Predict mode; vertical column `272 px / 16 = 17 px` per mark) | **Too few:** water drops partway, stairs remain submerged, slowly settles back.<br>**Too many:** pump sucks dry air at sump, rattles, settles back. | Water drains to sump line; millwright couples pump to streams so level stays down permanently; stairs uncover; keepers wave from dry floor. |
| `lift` (**C3 · Rescue Lift**) | Keepers roll the insulated cart (12 heatstones in `3 × 4`, 6 empty crested boxes on top) onto the lift. Counterweight rack is too heavy and jams the carriage; remove weights to match the loaded-car marker. | v0: `11 − ? = 8` (`3`)<br>v1: `11 − ? = 7` (`4`)<br>v2: `12 − ? = 8` (`4`) | **L1:** `13 − ? = 6` / `14 − ? = 8`<br>**L2:** `15 − ? = 7` / `15 − ? = 6`<br>**L3:** `16 − ? = 7` (Predict mode; 2-row rack `8 × 2`, `32 px` per weight) | **Too heavy (too few removed):** carriage groans and stays jammed at bottom.<br>**Too light (too many removed):** rack shoots up slightly and clanks back. | Millwright belts lift drum to pump's water wheel; hero, both keepers, and cart ride up to the daylight cliff dock. |
| `done` | **Payoff beat:** Keepers open cart, showing `3 × 4` warm stones + 6 crested boxes, and point at two distress kites above the clouds. Millwright stays below to tend the pump. | — | — | — | Action button: **To the cliff dock** (`sky.enter(g)`). |

- **Problem count:** 3 core builds, plus the measured actions between them as subtraction problems (rule 1): mooring the ferry at the cave mouth, climbing the uncovered stairs, and the lift ride's marks. Target 8 to 10 problems.
- **Art-chat handoff contract (`caverns_art.py` reads):** `m.task`, `m.start`, `m.goal`, `m.taken`, `m.water_level` (`0..1`), `m.crank_fitted`, `m.lift_y` (`0..1`), `m.wheel_angle`, `m.phase` (`roam`, `flood`, `dry`, `drain`, `shallow`, `sump_dry`, `heavy`, `light`, `ascend`).

---

## 3. World 3 · The Sky Islands (Multiplication)

**Modules:** `lantern/arrays.py` (`ArrayGrid` + `EqualGroups`), `lantern/sky.py` (`TaskSite` state + flight payoff), `lantern/sky_art.py` (rendering).

### Core Manipulatives (`lantern/arrays.py`)

Multiplication must look and feel like **rows × columns** and **equal groups**:

1. **`ArrayGrid` (S1 Glider & S2 Ferry Wing):**
   - A 2D frame of `rows` ribs/wings by `cols` sections per rib (`rows × cols`).
   - **L0:** Tap each row to stretch fabric across the ribs (`2` rows of `5`, `3` rows of `4`), with alternating row colors (`1 × 4`, `2 × 4`, `3 × 4`), then confirm the skip-counted total (`5, 10` / `4, 8, 12`) to lock the stitches.
   - **L1:** Set `(rows, cols)` to match the visible rib frame (`[r] × [c]`), then test.
   - **L2–L3 (Predict & Commit):** Predict total fabric squares (`rows × cols = ?`) before stretching the cloth; on a miss, cloth stretches partway and reveals row-by-row skip-counts (`4, 8, 12…`) so the child sees *why* without penalty.
2. **`EqualGroups` (S3 Cargo Cradle):**
   - `groups` containers (`6` crested boxes in `2` banks of `3`), each with `per_group` recessed sockets (`2` heatstones each).
   - Child clips boxes into banks and loads equal pairs (`6 × 2 = 12`). Tilt-test animation proves every stone stays seated.

### Branching `TaskGraph` (`lantern/sky.py`)

```mermaid
flowchart LR
    S1["S1 · Patch Rescue Glider\n(Array: 2 × 5..9)"] --> FW["Fly to Wing Pilot\n(Flight payoff, no math)"]
    S1 --> FC["Fly to Cargo Pilot\n(Flight payoff, no math)"]
    FW --> S2["S2 · Rebuild Ferry Wing\n(Array: 3 × 4 .. 5 × 5)"]
    FC --> S3["S3 · Clip & Load Cargo\n(EqualGroups: 6 × 2 = 12)"]
    S2 --> FLY["Launch Loaded Sky Ferry\n(Summit flight payoff)"]
    S3 --> FLY
```

| Task ID | Prereqs | Math & Scaling (`mul` skill) | Miss Physics | Payoff |
|---|---|---|---|---|
| `glider` (**S1**) | `()` | Two wings, `k` squares each.<br>**L0:** `2 × 5 = 10` (v1: `2 × 4 = 8`, v2: `2 × 6 = 12`)<br>**L1:** `2 × 6`, `2 × 7`<br>**L2:** `2 × 8`, `3 × 5`<br>**L3:** `2 × 9`, `3 × 6` (Predict mode) | Fabric sags on empty squares or bunches beside frame; never unbuilds finished parts. | Glider rolls onto launch track; both distress kites become clickable destinations. |
| `fly_wing` & `fly_cargo` | `('glider',)` | **Choose either kite first.** The flight is a multiplication problem in equal gusts (rule 1). Steer glider up/down along a forgiving wind ribbon (~4–5 s; reduced motion = direct glide), land, pick up pilot + their saved piece (torn rib or clip case), ride return current. | Wind bumps gently back onto ribbon; never fails or loses progress. | Rescued pilot steps onto dock with their physical ferry part; their kite disappears; their repair task unlocks immediately while the other kite stays visible. |
| `wing` (**S2**) | `('fly_wing',)` | Seat torn rib, then cover `ribs × sections` array.<br>**L0:** `3 × 4 = 12` (v1: `3 × 3 = 9`, v2: `4 × 3 = 12`)<br>**L1:** `3 × 5 = 15`, `4 × 4 = 16`<br>**L2:** `4 × 5 = 20`, `3 × 6 = 18`<br>**L3:** `4 × 6 = 24`, `5 × 5 = 25` (Predict mode) | Tethered hover test: under-patched wing dips; over-cut cloth overhangs with red crosses. | Sky ferry rises and hovers steadily on its tether above the dock. |
| `cargo` (**S3**) | `('fly_cargo',)` | **Amounts come from World 2** (rule 4); level 0 example: 6 crested boxes × 2 heatstones = 12.<br>**L0:** Clip 2 banks of 3 boxes, place 2 stones per box (live skip-count `2, 4, 6, 8, 10, 12`).<br>**L1:** Bigger equal groups from the carried amounts (rule 4), total unknown only.<br>**L2–L3:** Predict total (`6 × 2 = ?`) with cart closed, plus optional ballast balance (`4 × 3` / `4 × 4` / `5 × 4` wind-weights). | Deck tilts gently: unclipped boxes slide against the rail; uneven boxes leave cold/empty sockets blinking. | All 6 boxes lock with 2 glowing stones each; child can click any box to peek inside before departure. |
| `launch` | `('wing', 'cargo')` | **Payoff beat:** Pilots take controls, keepers board with empty cart, child steers ferry up summit wind to castle gatehouse (with village lights and turning mill visible below). | — | Unclips 6 boxes onto cart; enters **Dragon Mountain** (`mountain.enter(g)`). |

- **Introducing ×:** the first glider problem says "2 wings of 5" and shows `5 + 5 = ?` before `2 × 5`. The symbol appears beside numbers only after that (rule 6).
- **Flights are problems** (rule 1): each kite flight is measured in equal gusts, such as 3 gusts of 4 cloud marks.
- **Missing-factor problems (`6 × ? = 12`) wait for World 4**, where division is taught.
- **Layout envelope at `TOP_LEVEL`:** Even `5 × 5` on `S2` sits inside a `350 × 200 px` wing frame → `70 × 40 px` per cell (always countable and easy to click).
- **Art-chat handoff contract (`sky_art.py` reads):** `m.done`, `m.active`, `m.glider_pos`, `m.flight_t` (`0..1`), `m.flight_target` (`'wing' | 'cargo'`), `m.pilots_home` (`set`), `m.grid_rows`, `m.grid_cols`, `m.grid_filled`, `m.boxes_clipped`, `m.stones_per_box`, `m.ferry_hover`, `m.phase`.

---

## 4. World 4 · Dragon Mountain (Division)

**Modules:** `lantern/sharing.py` (`FairShare` + `GroupInto`), `lantern/mountain.py` (`TaskSite` + escort beats + finale), `lantern/mountain_art.py` (rendering).

### Two Distinct Division Manipulatives (`lantern/sharing.py`)

World 4 separates **partitive** and **quotitive** division into two physically distinct interactions:

1. **`FairShare` (Partitive Division — "share equally into `N` places", D1 Drawbridge & D2 Heaters):**
   - Shows `total` movable items in a pool and `bins` target containers (2 balance baskets, or 3 nursery heaters).
   - **Beginner action (L0):** Click any container to deal 1 item into it (or click a placed item to return 1), plus an optional **"Deal 1 to each"** button so a child feels round-robin sharing.
   - **Advanced action (L1–L3):** Type/pick the exact share per container (`1..9`), committing all containers equally on Test (Predict mode).
   - **Miss feedback:** Never confiscates items. If uneven (e.g., `5, 4, 3`), displays exact counts over each container, tilts the drawbridge or keeps the short room frosted, and allows immediate redistribution (`Move 1 from fullest to emptiest`).
2. **`GroupInto` (Quotitive / Measurement Division — "make groups of size `k`", D3 Paired Cradles):**
   - Shows `total` empty crested boxes (`6`) and double-cradle sockets (`3` rooms, each taking a pair of `2`).
   - Child clips boxes into groups of `2` (or predicts `6 ÷ 2 = ?` at L1–L3) and places one pair beside each heater.
   - **Miss feedback:** Seating a single box visibly leaves half the double socket bare and blinking; trying to make a triple will not fit the double bracket.

### Branching `TaskGraph` (`lantern/mountain.py`)

| Task ID | Prereqs | Manipulative & Scaling (`div` skill) | Miss Physics | Payoff |
|---|---|---|---|---|
| `bridge` (**D1 · Drawbridge**) | `()` | **`FairShare` into 2 balance baskets.**<br>The bridge needs the full weight *and* even baskets to lower: every stone goes in.<br>**L0:** `8 ÷ 2 = 4` (v1: `6 ÷ 2 = 3`, v2: `10 ÷ 2 = 5`)<br>**L1:** `12 ÷ 2 = 6`, `14 ÷ 2 = 7`<br>**L2:** `16 ÷ 2 = 8` (Predict mode)<br>**L3:** `18 ÷ 2 = 9` (Predict mode; 2-column basket stack keeps weights `>= 18 px`) | Uneven baskets tilt drawbridge chains toward the heavier side; bridge stays raised until equal. | Turn crank → both chains lower smoothly together; cart rolls across; parent dragon (who walks, not flies) now has a path to the nursery. |
| `heaters` (**D2 · Nursery Heaters**) | `('bridge',)` | **`FairShare`: the carried heatstones ÷ 3 heaters** (rule 4; level 0 example 12 ÷ 3 = 4). Too many in a room would overheat the eggs.<br>**L0:** Deal stones 1-by-1 across the 3 rooms (keepers demonstrate placing the first stone after 6 s idle).<br>**L1:** Deal or pick quota (`12 ÷ 3 = ?`), live count hidden until Test.<br>**L2–L3:** Predict quota per heater before unpacking; optional room-vent tuning (`15 ÷ 3 = 5` / `18 ÷ 3 = 6` / `21 ÷ 3 = 7` brass vent-pins) for extra division practice without altering the 12 stones. | Room with `< 4` stays frosted; room with `> 4` over-glows with red X on extra stones; instant redistribution with zero loss. | Frost melts from all three nursery windows. The **3 castle windows** seen dark from the skyline since World 1 light up gold. Six empty crested boxes remain. |
| `cradles` (**D3 · Paired Cradles**) | `('heaters',)` | **`GroupInto`: the carried empty boxes grouped in pairs** (rule 4; level 0 example 6 ÷ 2 = 3), scaling with level like every other problem.<br>**L0:** Clip boxes into pairs and place 1 pair beside each heater (`6 ÷ 2 = 3`).<br>**L1–L3:** Predict how many pairs (`6 ÷ 2 = ?`) before clipping, then verify visually as pairs snap into the 3 double sockets. | Single box leaves half the double socket bare and blinking; triple will not seat. | Three warm rooms now each have two cozy egg beds. |
| `egg_0`, `egg_1`, `egg_2` | `('cradles',)` | **Choose room order.** Each escort walk is measured and is a division problem (rule 1). Walk to gatehouse (on trips 2–3, parent meets hero at the bridge so return walks stay short), lead parent carrying 2 eggs to any open room, settle both eggs. | None. No egg can ever be lost on quit/reload (saved after each room). | First hatchling tilts its head at the beetle; next pairs press noses to the warm glass. All 6 distinct hatchlings reunite. |
| `finale` | `('egg_0', 'egg_1', 'egg_2')` | **Ending sequence:** Warmth thaws the parent dragon's stiff wing → parent + 6 hatchlings fly home down the rebuilt valley (sky ferry with keepers, lift + waving millwright, turning mill wheel, lit village homes, Pip in his cooking pot giving his blanket to the smallest hatchling). | — | Control returns at the village with **all 4 worlds open for free-roam and replay**. |

- **Art-chat handoff contract (`mountain_art.py` reads):** `m.done`, `m.active`, `m.bridge_angle` (`0..1`), `m.baskets` (`[left, right]`), `m.heaters` (`[r0, r1, r2]`), `m.rooms_warm` (`[bool, bool, bool]`), `m.cradles_seated` (`[bool, bool, bool]`), `m.rooms_hatched` (`[bool, bool, bool]`), `m.parent_pos`, `m.carrying_eggs` (`0 | 2`), `m.wing_thawed` (`bool`), `m.finale_t` (`0..1`).

---

## 4b. Needed in World 1 first

World 4 pays off the three dark castle windows. World 1 must show them: add the opening where the millwright points at the three dark windows (`millwright.point_castle`), and keep `scene.castle_windows` visible on the skyline (Campaign Plan). This is the first task before World 2.

## 5. Automated Invariant Suite (`tests/world_invariants.py`) & Build Order

### Shared Invariant Gate (Before Art Chat Starts on Any World)

> **Test discovery issue.** The repository runs `python -B -m unittest discover -s tests -v`. Name the runnable suite `test_world_invariants.py` so discovery includes it. The proposed `world_invariants.py` can hold helpers. Check that the new test names appear in the output.

Every new world must pass a headless invariant suite (`tests/world_invariants.py`) exercising all `(variant, level)` combinations before art commissioning begins:

1. **No single-click shortcuts:** Multi-part composition problems assert no single choice equals the full target.
2. **Monotonic difficulty:** Moving `Level L → L + 1` never shrinks target complexity or collapses a multi-step problem into a 1-click lookup.
3. **Countability floor at `TOP_LEVEL`:** Every countable stream, mark, weight, grid cell, stone, or box keeps `min(w, h) >= 12 px`, and every numbered box keeps `h >= font(14).get_height() + 2`.
4. **Full-selection UI bounds at `800 × 600`:** Render every task with `0`, `1`, partial, full, and invalid/tested selections; assert zero overlaps between bottom-bar goal text, equation chips, `ACTION`, `RETURN`, `ALERT` banner, and `guide()` bubbles.
5. **Branching, isolation, & resume safety:** Missing twice on Task A then solving Task B on try 1 increments `streak` cleanly; solving World 1 at Level 3 leaves `skills['sub'].level == 0`; playing every valid task ordering (both pilot orders in World 3, all room orders in World 4) with mid-task and mid-animation reloads produces zero duplicated supplies or lost passengers/eggs.

### Recommended Implementation Sequence

> **Review recommendation for Milestone 1.** Split it at the [first playtest](#first-playtest-and-stop-condition). Start with the five World 1 regression cases, then the gate and mooring when authorized. Hold the full cave build and art handoff until the two questions work.

1. **Milestone 1 (Shared Primitives + World 2):** Implement `lantern/skill.py`, `lantern/tasks.py`, `lantern/takeaway.py`, `lantern/caverns.py`, `lantern/caverns_art.py` (simple shapes), `Scene` world-routing integration, and `tests/world_invariants.py` + `tests/test_caverns.py`. Playtest Crystal Caverns, then hand off `caverns_art.py` to the art chat.
2. **Milestone 2 (World 3):** Implement `lantern/arrays.py`, `lantern/sky.py`, `lantern/sky_art.py` (simple shapes), and `tests/test_sky.py`. Playtest both pilot rescue orders and hover/cargo physics, then hand off `sky_art.py` to the art chat.
3. **Milestone 3 (World 4 + Finale):** Implement `lantern/sharing.py`, `lantern/mountain.py`, `lantern/mountain_art.py` (simple shapes), and `tests/test_mountain.py`. Playtest division modes, egg escorts, and valley flight finale, then hand off `mountain_art.py` to the art chat.
