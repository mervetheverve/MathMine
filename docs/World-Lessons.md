# Lessons from World 1, to apply to every new world

Gabe found each of these while playing World 1. Check every one before calling a world playable.

## Clear what to do
- [ ] The place that needs something blinks. No step relies on a button alone.
- [ ] Every action has a visible reason on screen (the crank exists because the parts are too heavy to carry).
- [ ] Every problem shows its equation in the bottom bar from the start, such as `? + ? = 10` or `10 − ? = 4`.
- [ ] Measured things are numbered on the scene: steps, pulls, turns, marks.
- [ ] No symbol that reads as another operation. Never put × beside a number unless the world is about multiplying.

## Math everywhere
- [ ] Every distance, repeat action or count (pulls, turns, pushes, steps) is a problem, not a free click.
- [ ] Every wrong try gets a big red banner that says why, plus a mark on the scene. Wrong tries cost nothing.
- [ ] Chosen numbers and placed parts can be clicked to take them back.
- [ ] Totals show only after a test, so the adding stays the child's job.

## Numbers that really get harder
- [ ] Two right first time in a row raises the level. Two misses on one problem lowers it. Misses stay with their own problem.
- [ ] Higher levels never become easier than level 0 (no one-pile answers, no smaller targets). A test checks every level and variant.
- [ ] The piles on offer include ones that do not fit, and never the whole answer as a single pile.
- [ ] No problem repeats the sum just before it.
- [ ] Each operation gets its own skill level, so World 2 subtraction starts easy even after hard addition.

## Physically believable
- [ ] Machines could really work: water lands where it turns a wheel, nothing passes through moving parts, ropes run to something that holds them.
- [ ] Wrong answers fail the way the real thing would (too few pulls and the river takes it back, too many and it hits the rocks).

## Built so it holds up
- [ ] State in `<place>.py`, drawing in `<place>_art.py`, so Chat can redo the art.
- [ ] Design the layout for the biggest numbers first (16 parts) and test that everything stays on screen and countable (8 px or more).
- [ ] Use a manipulative that fits the operation: for subtraction, start with the full amount on screen and take away, showing both taken and left.
- [ ] Keep each world to its planned problems with a physical payoff between them, as in the Campaign Plan.
- [ ] Save each finished step before its animation. Never touch live saves when testing.
- [ ] Tell Gabe to close and reopen the game after every change.
