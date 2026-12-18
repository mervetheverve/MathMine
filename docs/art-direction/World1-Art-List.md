# World 1 art and animation list, for Chat

Everything on screen in World 1 is still a simple placeholder shape. This is the complete list of what needs drawing and animating, place by place, with the rules that keep the game working.

Read [Handoff.md](Handoff.md) entries 10 to 15 for history. This file is the checklist to work from.

## Rules for every piece of art

1. **Only edit the `*_art.py` files and `assets/lantern/`.** The state files (`mill.py`, `boardwalk.py`, `homes.py`, `ferry.py`, `piles.py`, `scene.py`) own the steps, positions, hit boxes, timing and saves. If a drawing needs something to move, ask for it rather than changing those files.
2. **Keep every position.** Clickable places are rectangles and points defined in the state files (`slot_point`, `gauge_rect`, `hoist_rect`, `patch_rect`, `ring_point`, `support_rect`, and others). Art must be drawn on them, and must not cover them.
3. **Counts change.** The number of boards, pegs, rungs, rings, pulls, turns and steps comes from the problem and can be anywhere from about 5 to 16. Never draw a fixed number of places. Draw from the job, the same way the placeholders do.
4. **Machines must be physically possible.** Gabe checks this. Water must land where it pushes a wheel round. No post, rope or shaft may pass through a moving part. Ropes run to something that holds them.
5. **The place that needs something blinks.** Every empty slot, gap or socket the child must fill uses `blink(m, t)`. Keep a clear blinking state in every redesign.
6. **Every wrong try shows its reason.** A big red banner (`alert`) plus a visible mark on the scene: red crosses on parts that were too many, empty blinking gaps where parts are missing.
7. **Numbers stay readable.** Pile parts can shrink to about 8 px wide and go onto two rows (`m.rows`). Numbered marks can be as short as 9 px. Art must still be countable at those sizes.
8. **Never put an × or a 2× next to a number.** It reads as times. The remove badge on a chosen number is a small red up arrow.
9. **Reduced motion.** When `g.reduced` is on, `t` is 0. Each animation must still show its end state clearly with no motion.
10. **Colors mean things.** Two timber shades (`COLORS` 1 and 2 in `site_art.py`) show which pile each part came from. Gold means "click here". Red means "wrong". Keep those meanings.

## Shared pieces (`site_art.py`, used everywhere)

| Piece | What it is | Notes |
|---|---|---|
| `sky`, `river` | Night sky and moving river | Shared by all four places after the bridge |
| `actors` | The hero, Pip the firefly, and helpers | Walk cycle, facing, idle |
| `rack` and part icons | The row of number piles at each problem | Each place passes its own part icon (board, paddle, rope, turn arrow, push arrow, shingle, rung, peg, pull) drawn in 14 × 20 px, scaled down when tight |
| `chip` | A chosen number in the bottom bar, with its red up-arrow remove badge | |
| `guide`, `arrow` | The red speech bubble ("Click the pulls") and bouncing gold arrow | |
| `spotlight` | Gold glow on the place to go next | |
| `cross` | Red cross on a part that was one too many | |
| `frame` | Top title, back button, pause button, bottom bar, action button, red alert banner | The bottom bar always shows the sum, like `? + ? = 10` or `4 + ? + ? = 16` |

## The bridge (F1, `art.py`)

- Landscape, deck boards, abutments, posts and cords.
- The deck gap that blinks, number stones, and the sockets that stay visible when a unit is lost.
- Flag raise when the bridge is done, the festival moment.
- The kingdom courtyard and palace (`assets/lantern/courtyard.png`, `palace.png`).

## The old mill (`mill_art.py`)

Steps in order: channel, paddles, tow rope, sluice gate, winch, crank, hoist.

| Beat | Drawn by | State to read | Animation |
|---|---|---|---|
| Waterfall and backdrop | `backdrop`, `falls` | always | Falling water loop |
| Channel boards fill the gaps | `channel`, `trough` | `m.step == 0`, `laid(m)` | Gaps blink, boards drop in. Too many: crossed boards. Too few: water spills short (`spill`, 1.9 s) |
| Water flows along the channel | `channel`, `falling` | `m.wet`, phases `spill`, `flow` | Water front runs to the spout and pours onto the far side of the wheel |
| Paddles fastened to the wheel | `wheel`, `paddle` | `m.step == 1`, `slot_point(i)` | Empty slots blink. Wrong count: paddles shake loose (`loose`, 1.1 s) |
| Wheel turning | `wheel`, `chain`, `gear` | `m.angle`, `m.speed` | Turns clockwise. Water drips from the paddles on the falling side. A chain drives the small gear |
| Tow rope tied from pulley to winch | `towline`, `rope` | `m.step == 2`, `KNOTS` | Gaps along the rope blink. Wrong count: rope snaps (`snap`, 1.1 s), then reseats |
| Sluice gate lifted by turns | `channel`, `gauge` | `m.step == 3`, `gauge_rect` | Numbered marks beside the gate. Gate rises as far as it was turned, then drops (`stick`, 1.5 s) |
| Winch pulls the raft to the landing | `winch`, `raft`, `distance` | `m.step == 4`, `m.space_rect(i)` | The bank is a numbered line. The raft moves as far as it was pulled. Too few or too many: it drifts back (`drift`, 3 s). Right: `tow` (3.8 s) |
| Crank made on the lathe | `dial`, `crank`, `shed` | `m.step == 5` | Turns on a dial. Wrong: lathe jams (`jam`, 1.2 s). Right: lathe spins and the crank moves to the hoist socket (`lathe`, 2.6 s) |
| Hoist lifts the house parts | `hoist`, `lifted`, `house_parts`, `lift_marks` | `m.step == 6`, `hoist_rect`, `m.load` | One mark per turn up the post. Wrong: parts drop back (`drop`, 2.6 s). Right: up and onto the cart (`load`, 4.2 s) |
| The cart and the millwright | `cart`, `millwright` | after the winch | The millwright waits by the hoist, then rides along to the ferry later |

## The high boardwalk (`boardwalk_art.py`)

| Beat | Drawn by | State to read | Animation |
|---|---|---|---|
| Two rails of planks, each 10 long | `rails`, `plank`, `slot` | `m.step == 0`, `m.rails` | Front and back rows. Wrong: the ramp wobbles and tilts (`tilt`, 1.7 s) |
| Ramp steps laid across the rails | `ramp` | `m.step == 1`, not `m.laid` | Gaps blink, steps rise in (`rise`, 1.5 s) |
| Push the cart up the ramp | `ramp`, `cart` | `m.laid`, not `m.pushed` | Steps are numbered. The cart climbs one step per push, then rolls back if short. Too many: it hits the stop at the top and rolls back (`slide`, 2.6 s) |
| Walkway boards to the houses | `walkway`, `board` | `m.step == 2` | Gaps blink |
| Wood delivered to both houses | `deliveries`, `home` | after the walkway | Unload (`unload`, 0.9 s) |
| Empty house outlines and emblems | `home`, `roof` | always | Dashed outlines until built |

## The two homes (`homes_art.py`)

Pip's house and the treehouse can be built in either order.

| Beat | Drawn by | State to read | Animation |
|---|---|---|---|
| Supports carried and set under each house | `supports`, `house` | stage `SUPPORTS`, `support_rect(i)`, `m.carry` | Nine supports on the ground, two spare. Wrong: the house leans (`lean`, 1.6 s) or slips (`slip`, 1.3 s). Right: `prop` (0.9 s) |
| Roof shingles | `house`, `places` | stage `ROOF` | Rows of shingle places blink. Right: roof settles (`roof`, 0.9 s) |
| Ladder rungs | `ladder` | stage `FAMILY`, not `m.laid[h]` | Rung places blink. Up to 12 rungs |
| Families walk home | `family`, `animal`, `flag`, `emblem` | stage `FAMILY` once the ladder is in, phase `home` (2.2 s) | The family follows the hero and waits if left behind. Flags go up |

## The river ferry (`ferry_art.py`)

| Beat | Drawn by | State to read | Animation |
|---|---|---|---|
| Hull patched, then launched | `hull`, `cradle` | step `HULL`, `patch_rect` | Boards fill the hole. Wrong: it leaks (`leak`, 1.2 s). Right: slides into the water (`launch`, 1.9 s) |
| Rudder pegged on | `rudder`, `blade` | step `RUDDER`, `peg_point` | Wrong: it wobbles (`wobble`, 1.2 s). Right: it hangs and steers (`hang`, 1.3 s) |
| Haul line threaded through rings | `haul_line` | step `LINE`, `ring_point(i, need)` | Some rings already have rope. Wrong: the line hangs slack (`slack`, 1.3 s) |
| Everyone boards | `crew`, `people` | phase `board` (1.7 s) | The millwright brings the crank |
| Pulling upstream | `hull`, `way` | step `HAUL`, `m.trip` 0 to 1 | Numbered pull marks along the water. Too few: the river takes it back. Too many: it hits the rocks (`drift`, 3 s). Right: `haul` (4.6 s) |
| The caves answer | `caves` | `m.step == DONE` | Two lanterns light up inside the cave mouth. This sets up World 2 |
| The homes in the distance | `homes` | always | |

## Sounds already cued

`select`, `pickup`, `wood`, `loose`, `miss`, `correct`, `chime`, `blueprint_complete`, `festival`. Each finished step plays one, so animations should line up with them.

## Checking your work

- Run `python -B -m unittest discover -s tests` from the repository root. All tests must still pass (125 today).
- Play every place at the easy level and with harder sums. Look at the biggest counts (16 places) and the smallest.
- Check each wrong try once, so its red banner and scene mark both show.
