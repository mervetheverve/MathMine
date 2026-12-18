# MathMine

**Single source of truth for Worlds 2 to 4:** [docs/Worlds-2-4-Logic-Design.md](docs/Worlds-2-4-Logic-Design.md). Everyone builds and draws from it and changes it first if something must change (Gabe, 18 December 2026).

**Campaign plan locked.** Read [the four-world rescue plan](docs/Campaign-Plan.md) (Draft 2) and [handoff entry 15](docs/art-direction/Handoff.md) before designing more levels or animation. World 1 is playable from the bridge to the caves: the old mill, the high boardwalk, the two homes and the river ferry. Everything after the bridge uses simple placeholder shapes. The other builds below are earlier prototypes.

## Install on another Windows PC

**Release status** — The current installer predates the repair mechanic, the Lantern Kingdom, player profiles and the Classic worlds overhaul. Test the latest changes from source. Batch installer builds at release time.

Copy **releases/MathMine-Setup.exe** to each 64-bit Windows PC. Sign in as the child who will play, run setup and choose OK. Double-click the MathMine desktop icon. The installer includes the runtime and does not change startup settings. It is a local unsigned family build. See [Windows setup notes](tools/windows/README.md) for backup, updates and build instructions.

## Run from source

Double-click **Play-MathMine.cmd** on Windows or run `python main.py` from this folder. The game uses Python and Pygame (tested with Python 3.13 and Pygame 2.6.1).

## Players and saves

The game opens with **Who is playing?** Each child picks a picture and, if they like, a name. Every player has their own folder in `saves/profiles/` holding both the crossing and the Classic worlds. Saves from before players existed are copied once into a player called First game, and the originals stay where they were. Each Classic save keeps its last good copy beside it. Starting over asks first and sets the old save aside. The `saves/` folder stays out of Git.

## The Classic worlds

Walk over stones to collect them, then press Space at the crafting station. A wrong answer never costs anything. Each different miss brings more help, ending with an example that uses stones the child really has or can reach. Press Space at a portal to travel. Each world keeps its project, bag and stones. A world is complete when its portal is full and at least one project is finished, and that opens only the next world. With a full bag, press 1 to 8 to put a stone down.

## The Lantern Kingdom

Double-click [Play-Kingdom-Demo.cmd](Play-Kingdom-Demo.cmd) or run `python main.py --kingdom-demo` to see the completed courtyard immediately. This preview never opens a save. Press Escape and select **Rebuild courtyard** to try all six puzzles. Select **Show full courtyard** to jump back to the finished scene.

[Watch the moonlight close-ups](docs/art-direction/MathMine-Moonlight.mp4) or [see the playable sequence](docs/art-direction/MathMine-Kingdom.mp4).

The courtyard is a demo only. The bridge now leads to the old mill. Click the treehouse or watermill plaque. Complete both to raise the castle and hatch the egg. Move with arrows, WASD or a click. Space visits the nearest unfinished project. Keys 1, 2 and 3 visit the tree, mill and unlocked castle. During a puzzle, press the number you want to choose. Escape closes a puzzle or pauses play. The first mistake gives a hint. A second miss can undo one step of the current unfinished project. Completed sites stay safe. Click Bridge or press B to go back.

## The old mill

Cross the bridge and press Space. The village's house parts are stuck on a raft across the water, and the mill can pull it in. Fill the 5 gaps in the channel, then fit 8 paddles on the wheel. Click piles of parts or press their number to add them or take them back. Press Space or the gold button to walk over and test. A wrong test costs nothing: water spills at the gap, or the empty slots flash. Any set of piles that fits works. Then tie the snapped rope, work out how many turns open the sluice gate and how many pulls bring the raft to the landing. The house parts are too heavy to carry, and the hoist beside the raft has no crank. Work out the lathe turns that make one, then how many turns lift the parts up and onto the cart. If nobody does anything for six seconds, the beetle flies to the problem. Every finished step is saved.

## The Lantern Crossing

[Watch the new damage and repair sequence](docs/art-direction/MathMine-Repairs.mp4). The first wrong submission costs nothing. The next two each loosen one piece. Solve the task and count the missing pieces to repair the crossing.

[Watch the recorded playthrough](docs/art-direction/MathMine-Crossing.mp4) · [View a live frame](docs/art-direction/live-walk.png)

Walk with arrows or WASD, or click the stones. Press Space or click the landing to build. In the tray, click stones or use arrows and Space. Select Build with Enter. On a miss, replace one stone and try again. Escape closes the tray or opens the pause menu. Choose a pennant, then walk all the way across.

Sums grow with the player. Two problems in a row solved on the first try move up a level: first small sums, then 9 and 10, then sums that cross ten like 8 + 4, then bigger ones like 7 + 8. Two or more wrong tries on one problem move down a level. A problem never changes once it has been shown.

The crossing saves to the chosen player. Escape opens sound, motion, replay and Classic worlds. Replay adventure starts the whole adventure again after confirmation, with different numbers. There are three sets. Launch the old four-world prototype directly with `python main.py --classic`. Relaunch to return to the crossing.

## The high boardwalk

From the finished mill, go on to the landing. The houses are too high to reach. Put the raft's four bundles of planks on two rails so that both are 10 long. Click a bundle or press its number to place it or take it back. Click a rail or press Tab to choose where the next bundle goes. A wrong pairing leaves one rail short and one long, and costs nothing. Then work out how many of the ramp's steps are missing, how many pushes take the cart to the top, and how many boards the walkway needs.

## Two homes

Finish either house first. Click a house or press Tab to switch. Work out how many supports are missing, take that many from the pile, or press the number, and set them. The house leans if there are too few. Cover the roof with shingles, find the ladder's missing rungs, then walk the family in. Their window lights up and their workshop opens.

## The river ferry

With both families home, go on to the ferry. Patch the hole in its hull, peg the rudder so it can steer, and thread the rope maker's line through the rings along the bank. Then the millwright climbs aboard with the crank, and you work out how many pulls reach the caves. Too few and the river takes the ferry back. Two lanterns answer from the cave, and World 1 is finished.

## Design and production

Start with the [visual handoff](docs/art-direction/Handoff.md). The [art direction](docs/art-direction/Art-Direction.md) and [animation and production guide](docs/art-direction/Production-Guide.md) are the original targets. Files named live-*.png are rendered game captures.

Run `python -B -m unittest discover -s tests -v` for automated checks. Run `python -B tools/preview_crossing.py` to reproduce the chapter captures without loading family saves. Add `--movie` to record video with FFmpeg on PATH.

For earlier gameplay findings and engineering work, read the [audit](docs/audit-2026-12-16/MathMine-Audit.md) and [implementation plan](docs/audit-2026-12-16/Implementation-Plan.md). The older project_state.md predates the four playable worlds.
