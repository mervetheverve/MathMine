# MathMine | The night the river rose

> **Worlds 2 to 4 are now designed in [Worlds-2-4-Logic-Design.md](Worlds-2-4-Logic-Design.md), the single source of truth.** Where this plan and that file differ for Worlds 2 to 4, that file wins.

**Final campaign plan · Locked 16 December 2026 · Draft 2**

This is the campaign route for the Lantern build. It replaces Draft 1 and folds in two reviews: the chain critique and the code review notes in [the updated audit](audit-2026-12-16/MathMine-Audit.md#follow-up-review--lantern-crossing-kingdom--classic-status-16-december-2026). [Decisions from review](#decisions-from-review) lists what changed and why. The current crossing and courtyard remain playable prototypes. World names are working titles.

**Design rule.** Every world has a disaster, people who need help and a visible end state. Every build names the blocked action, where its materials come from, the quantity the child handles and who or what uses the result next. Every world takes in at least one thing the player made or carried from the world before, and hands on at least one thing the next world needs.

## What a child is trying to do

**Bring everyone home after the storm.** The first person you meet is a little otter named Pip. He is sitting in a cooking pot on the high bank with a wooden spoon for a paddle. Your lantern beetle lands on the spoon. When you approach, Pip points across the flood at two empty sets of stilts. "That one was our kitchen. Can we go home?"

**The stakes are named on the first screen.** The millwright sits beside Pip. She points past the river to three dark windows high on the mountain. "Every winter the cave keepers bring warm stones down the river in the dragon's cradle boxes. Our ferry carries them up to the nursery. The storm took the ferry, and the keepers haven't come." From then on the player has two goals: Pip's home, and the cold windows. The first leads straight into the second.

The storm tore through one continuous valley. The flash flood took the riverside homes and the ferry. Debris and flood water trapped the cave keepers. The gale tore the sky ferry and scattered its crew. Lightning broke the nursery heaters, and the cold storm left the parent dragon's wing too stiff to fly. The damage is visible from the start. The three nursery windows are the last lights to come back on. Nobody is racing a clock: the parent keeps the eggs warm under its good wing beside the gatehouse fire.

**The beetle is the guide.** When the child is stuck, the lantern beetle flies to the broken link and pulses there: the dry channel, the slack towline, the empty paddle socket. It never names a number. It shows where the cause is.

| World | What the player sees first | Promise to the player | What it hands to the next world |
|---|---|---|---|
| 1 · Willowbank Forest · Addition | Two families on high ground. Homes and ferry swept away. Village timber stranded on the mill's raft. | Get both families into dry homes and the ferry running. | The river ferry, the millwright and the pump crank she makes on the rebuilt mill. |
| 2 · Crystal Caverns · Subtraction | Two keepers wave from a dry ledge above a flooded gallery. | Get both keepers and their cargo out. | Twelve heatstones, six empty crested cradle boxes and both keepers at the cliff dock. |
| 3 · The Sky Islands · Multiplication | Two distress kites over separate islands. The sky ferry is grounded with a torn wing. | Bring the pilots home and fly the stones to the castle. | A loaded ferry at the gatehouse: six boxes, two stones in each. |
| 4 · Dragon Mountain · Division | A parent dragon with a frost-stiff wing guards six eggs in the cold gatehouse. | Warm three nursery rooms and settle every egg. | The family heals, hatches and flies home down the route the player rebuilt. |

**The whole trip in one picture**

```mermaid
flowchart TD
    A["Opening: Pip asks to go home; the millwright names the cold windows"] --> B["F1 Cross the river"]
    B --> C["F2 + F3 Restore the mill; the wheel winches the raft ashore"]
    C --> D["F4 Build the high boardwalk"]
    C --> P["Mill lathe turns a pump crank"]
    D --> E["F5 Two homes; families make hull, rudder and haul line from raft cargo"]
    E --> F["Fit the ferry and travel upstream"]
    P --> F
    F --> G["C1 Divert the streams so four drive the pump"]
    G --> H["C2 Fit the crank and drain the gallery"]
    H --> I["C3 Balance the lift; ride up with keepers, stones and boxes"]
    I --> J["S1 Patch the rescue glider"]
    J --> K["Rescue the wing pilot with the torn rib"]
    J --> L["Rescue the cargo pilot with the locking clips"]
    K --> M["S2 Rebuild the ferry wing"]
    L --> N["S3 Clip six boxes and load two stones in each"]
    M --> O["Fly the loaded ferry to the gatehouse"]
    N --> O
    O --> Q["D1 Lower the drawbridge"]
    Q --> R["D2 Share twelve stones among three heaters"]
    R --> S["D3 Pair the six boxes into cradles"]
    S --> T["Settle the eggs; the wing heals; fly home to the village"]
```

**Cut test.** Cover a build with your thumb. If the next action is still physically possible and nobody loses anything, remove that build. A quest flag, prize, prettier view or arbitrary locked door does not count as a consequence. A player should be able to point to the missing connection.

**What travels the whole way.**

| Carried thing | Where it comes from | Where it is used |
|---|---|---|
| River ferry | Pip's family rebuilds the hull and rudder, the rope maker spins the line (F5) | Carries the player and millwright to the caves. Returns in the ending. |
| Pump crank | The mill lathe, powered by the wheel the player rebuilt (F3) | Works the mill's hoist first, then drives the cave pump (C2). |
| Millwright | Rescued in F1 | Makes the crank, couples the pump and lift to the stream (C2, C3), then tends the pump. |
| Twelve heatstones | The keepers' insulated cart, three rows of four (C3) | Packed two per box (S3), shared four per heater (D2). |
| Six crested cradle boxes | Stacked empty on the keepers' cart (C3). The castle crest is visible on the gate from the opening. | Clipped onto the ferry (S3), emptied (D2), paired into cradles (D3). |
| Two keepers | Rescued in C3 | Ride the ferry with the cart. Show how a heater takes stones (D2). |

## 1 · Willowbank Forest

**"Get Pip and his neighbors home."** Two family pennants hang over the camp. Each moves to its own house when that family walks in. The original bridge stays as the first part of the rescue. From its far end the player can see the waterwheel and the stranded raft.

**Geography.** Camp, Pip, the millwright and loose bridge parts are on the near bank. The far bank holds an intact mill shed, a dry wooden channel and the mill's winch, with its towline thrown off the drum. The main waterfall runs past the shed. Just below it, the mill's own timber raft is stuck beyond wading depth. It was tied to the mill's towline when the storm hit. The old village platforms and the ferry landing are on the far bank above the flood mark. The route to the caves goes upstream against the current.

| Build | Blocker and hands-on math | What the player can do because of it |
|---|---|---|
| F1 · Rescue bridge | The families and the millwright are on the near bank. The village is on the far bank. Join 1 + 2 deck sections, 2 + 3 lengths of rope and 2 existing posts + 2 new ones. Use salvage at camp. This is the playable Lantern Crossing. | Cross with the millwright. Follow her along the bank to the channel. The families now have a walking route to the village. |
| F2 · Mill channel | The waterfall bypasses the wheel. Lay a run of 3 + 2 trough sections from the falls to the paddles. Material comes from the mill's repair rack. | Pull the sluice handle. Water hits the bare wheel rim. The beetle lands on an empty paddle socket. The flood has washed the paddles into a heap in the shed corner. Close the sluice to fit them. |
| F3 · Waterwheel and winch | Fit 4 + 4 paddles from the heap. Reseat the thrown towline on the drum, reopen the sluice and pull the winch lever. | The wheel turns an axle. A small gear turns a large gear on the rope drum. The drum winds the line and tows the raft to the landing. The house parts are too heavy to carry and the hoist has lost its crank. Cut one on the shed lathe, driven by the same axle, then crank the parts up onto the cart. The millwright lends the crank to the cave trip when the ferry leaves. (Changed 17 December 2026 after Gabe's playtest: the crank had no visible purpose.) |
| F4 · High boardwalk | The landing sits below the remaining house stilts. The ramp has two rails of equal length. Build each rail from a different bundle of planks that totals ten, for example 6 + 4 and 7 + 3. | Walk up the ramp. Roll the timber cart along the deck to both house plots. The same route carries families and workshop goods afterward. |
| F5 · Two workshop homes | Choose the order. The raft carries twenty deck planks in four bundles (used in F4), seven replacement supports, two roof kits and two labeled workshop bundles. Each foundation still has some supports. Fill the gaps with 2 + ? = 5 and 3 + ? = 7. Each family finishes its roof from its kit. | Walk each family home as soon as its house is ready. Each family carries its own workshop bundle inside and opens its workshop below. |

| Home | Why this family matters | Its bundle from the raft | Visible effect at the landing |
|---|---|---|---|
| Pip's boatyard loft | Pip's family runs the village ferry. The hull split against the rocks and the rudder snapped. The loft has the raised repair cradle. | Patch boards and a rudder blank | Pip's parent patches the hull and slides it into the water. Pip carries the new rudder down the ramp. |
| Rope maker's treehouse | The ferry is hauled upstream on a line against the rapids. The loom stands between the new posts. | A fiber bale | The rope maker spins the haul line and hands the coil to the child. |

The workshop work belongs to the families. They are the village ferry crew, so they are the ones who can fix it. The child installs what they make: thread the line through the riverside guide rings, then drop the rudder onto its pins. Each one is a sum about the real parts: boards in the hull, pegs in the rudder, rings on the bank, pulls to the caves. (Changed 17 December 2026: Gabe wants every distance and repair to be a problem.) A missing part points back to its maker. Parts delivered early wait on labeled stands.

**Payoff.** Both families are home when the last pennant moves. Let the child linger inside either home. With hull, rudder and line fitted, the child, the beetle and the millwright board while Pip waves from the boatyard landing. The millwright brings the pump crank. Pull the line to travel upstream. Two answering lantern flashes come from the cave mouth: the keepers are alive.

**Waterwheel reality check.** One continuous sightline connects the channel outlet, paddles, axle, gears, drum, taut rope and raft. Divert only a branch of the falls. Once the raft docks, the winch disengages so the turning wheel cannot pull the raft through the dock. The boardwalk and houses use exactly the raft's cargo. No construction asks for boards from the raft before it arrives.

**Math count.** F1 is the existing three-sum tutorial. F2 to F5 add five more problems. That's one fewer than Draft 1, which had three homes.

## 2 · Crystal Caverns

**"Get both lantern keepers out."** The river ferry's bow stays in view at the landing. One keeper flashes twice from a dry ledge. The other points to the insulated mine cart. It holds twelve heatstones in three rows of four, with six empty cradle boxes stacked on top. The boxes carry the castle crest. Beyond the ledge, the lift rails climb straight up the cliff to daylight.

**Geography.** Ten streams pour from the high intake into a flooded lower gallery. The old overflow can be reached from the boat. It drains into a sinkhole that falls away from the valley, never toward the village. A small stream-driven pump sits on a shelf halfway down. Its paddle wheel has four slots. The lift landing is on the gallery floor.

| Build | Blocker and hands-on math | What the player can do because of it |
|---|---|---|
| C1 · Overflow gate | Ten streams flood the gallery. The pump's wheel has four slots: more water floods it, less can't turn it. Refit the sliding shutters and send streams down the overflow until exactly four still reach the pump. Slide shutters back and forth to see both sides before locking: 10 − 6 = 4. | The upper pool drains to the pump shelf. Moor the boat and walk onto the exposed shelf. Four streams turn the pump wheel, but the pump has no crank. The lower landing is still under water. |
| C2 · Drain pump | Fit the crank from the mill. Lower a nine-mark water column to the two-mark sump line. Choose how much to pump, then work the crank. | Seven marks drain. The millwright couples the pump to its four streams so the level stays down. Walk down the uncovered stairs to the keepers and roll their cart onto the lift. |
| C3 · Rescue lift | The loaded lift's counterweight rack is too heavy and jams the carriage. Take weights off eleven until eight match the loaded-car marker. | The millwright belts the lift drum to the pump's water wheel. Pull the lever. Ride up with both keepers and the cart. The cliff dock opens directly onto the landing. |

**Payoff.** The keepers step onto the dock and open the cart. Count twelve warm stones in three rows of four. One keeper lifts a crested box: "Two stones to a box, the way the dragon likes them." The other points out two distress kites above the clouds. The millwright stays below to tend the pump. "I'll keep the lift running for your trip home." The lift stays available for the return.

**What children should discover.** Sending six streams away leaves four for the pump. Draining seven marks leaves two below the floor. Taking three weights off eleven leaves eight. Let the child try any split before committing. Never refill a finished gallery, wash someone away or remove cargo as a penalty.

## 3 · The Sky Islands

**"Bring the pilots home and fly the warm stones up."** From the dock, two bright distress kites mark separate islands. The sky ferry is moored here. Its wing is torn and one rib is missing. Its cargo bay has no locking clips. The gale blew the missing rib onto one island and the clip case onto the other. Each pilot landed with the piece they were trying to save. The keepers stay with the cart and will ride the ferry.

**Geography.** Sheltered crosswinds connect the dock to the two lower islands. A small two-seat rescue glider can ride those currents. A high, uphill wind corridor leads to the castle. The glider cannot climb it or carry the cart. Both routes show on one windsock map.

| Build | Blocker and hands-on math | What the player can do because of it |
|---|---|---|
| S1 · Rescue glider | The glider sits on its rollers in the hangar with its wing fabric stripped. Each wing frame has five empty squares. Patch both wings: two rows of five. | Roll it onto the launch track. Choose either kite. Steer down a forgiving wind path, land, pick up the pilot and their piece, and ride the return current. Repeat for the other island. No second glider or repeated quiz. |
| S2 · Ferry wing | The wing pilot brings back the torn rib. Seat it, then stretch fabric over three ribs, four sections per rib. Trace the 3 × 4 array with a finger or cursor. | The ferry holds steady above the dock during a tethered test. It can lift a load, but loose cargo would slide out. |
| S3 · Cargo cradle | The cargo pilot brings back the clip case. Clip the six crested boxes into two banks of three on the deck. Each box holds two stones. Count six twos to seat all twelve. | Load the stones from the cart. Each pair stays seated when the deck tilts. The child can open any box before departure. |

**Choice with a purpose.** Rescue either pilot first. Their repair is available as soon as they land. The other kite stays visible. S2 and S3 can happen in either order. The dock has sailcloth and fabric for both builds. No island asks the child to gather materials. Each pilot simply flies home with the piece they saved.

**Payoff.** Both pilots take their controls. The keepers climb aboard with the empty cart. The child steers the loaded ferry up the summit wind and lands beside the castle gatehouse. Below are the river ferry, the turning mill and the two homes with their lights on. Unclip the six crested boxes. Each has carried exactly two heatstones. Roll all six onto the cart.

## 4 · Dragon Mountain

**"Warm every nest and bring all six babies home."** One view shows the parent dragon, all six eggs and three dark nursery towers. The parent's wing is frost-stiff and folded. It can walk but not fly. The castle has stood on the skyline since the opening scene. The player is restoring a real building, room by room.

**Geography.** A raised drawbridge separates the gatehouse from the nursery across a ravine. The parent and eggs wait on the gatehouse side by its fire. The parent cannot fly the eggs across. Each nursery room has an empty heater and one double cradle socket beside it. An empty space shows wherever a part belongs.

| Build | Blocker and hands-on math | What the player can do because of it |
|---|---|---|
| D1 · Castle drawbridge | Rehang the two side chains. Share eight iron weights from the gatehouse rack between the two balance baskets. Each takes four. | Turn the crank. Both sides lower together. Push the cart and boxes across. The parent, who can't fly, will walk the eggs over this same bridge. |
| D2 · Nursery heaters | The keepers show how a heater takes stones. Unpack the six boxes and share twelve heatstones among three heaters: four each. Count the stones where they sit. | Test each room. Frost clears from its window and the floor is safe for the nest. The three windows seen from Pip's camp now shine. Six empty crested boxes remain. |
| D3 · Paired cradles | Each heater has one double socket. A single box won't seat. Clip the boxes together in pairs with their own fittings. How many pairs can you make from six boxes? Fit one pair beside each heater. | Three rooms now have two warm beds each. The child can lead the parent to a safe place for the eggs. |

**Payoff.** Walk back across the drawbridge. The parent carries two eggs at a time and follows the player to any room with open beds. The child chooses the first room, settles both eggs and opens the vent. On later trips the parent meets the child at the bridge, so each return walk is short. The first hatchling copies the beetle's head tilt. The next two press their noses to the glass. Count six distinct hatchlings reunited with the parent. No creature can be lost by closing the game.

**Ending.** The warm nursery thaws and loosens the parent's stiff wing. It flies for the first time since the storm, with the hatchlings following. The family flies down the route the player rebuilt. The sky ferry rides the summit wind with the keepers aboard, the lift rises at the cliff and the millwright waves from the pump. The mill wheel is still turning when the village comes into view. Pip is waiting in his cooking pot with a blanket. He gives it to the smallest hatchling, who curls up in the pot. Give control back at home. The child can walk the boardwalk, enter a house, ride both ferries or visit the nursery. A celebration may follow the reunion. It never replaces it.

## Does the route hold together?

| Remove this | What would visibly fail | What the child can point to |
|---|---|---|
| A section of the mill channel | Water misses the wheel. The raft stays offshore and the lathe can't turn. | The gap and the spill below it. |
| The gear or towline | The wheel spins but the drum or raft stays still. | The break between moving and still parts. |
| Either workshop home | One family sleeps at camp and the ferry has no hull or no line. | The camp pennant and the empty stand at the dock. |
| The pump crank | The pump wheel turns but nothing drains. | The empty crank socket. |
| The overflow gate | Ten streams flood the four-slot pump. | Water spilling over the pump wheel. |
| Either pilot | The ferry has no wing rib or no cargo clips. | The remaining kite and the empty control seat. |
| The drawbridge | The cart and the parent can't reach the nursery. | The raised bridge and the parent's folded wing. |
| One heatstone | One room stays cold. | Eleven stones across twelve places. Offer to redistribute right away. |
| One box | One egg has no bed, and a single box won't seat. | A bare half of the double socket. |

These are design checks. Never take away a finished part to demonstrate a failure. Use a preview or a test fixture.

## Learning and pacing

- **One objective at a time.** Keep a picture of the local rescue in the corner. Touch it to see who still needs help. When the child reaches a blocked site, show the cause in the world first. The beetle flies to it.
- **Play between problems.** Let the child work the winch, board the raft, escort a family, ride the lift and fly the glider. These actions are the reward. They need no extra arithmetic prompt. Avoid making the child walk a long empty route twice.
- **The numbers belong to things.** Use movable objects before symbols. Joining, taking away, making equal groups and sharing must look and feel different. A tag reading "12" on a generic crate cannot replace twelve visible objects. Accept every arrangement that actually works.
- **Keep both girls on the same adventure.** A beginner can tap to count, match outlines, use paired bundles or deal items around a circle. A more experienced player predicts the missing quantity, makes an array or explains the inverse. For example, a child who needs smaller steps can deal the twelve stones one at a time around the three heaters. Show the same warm rooms. Track supported and independent work separately. Because the 17 fixed base problems are tuned for beginners, offer optional higher-tier number sets (or Classic / replayable higher-tier builds) so an older sibling stays challenged.
- **Progress through understanding.** Start with visible quantities, then hide one quantity, then ask for a prediction on a different object. Repeat a concept in a new context when support was needed. Let a finished rescue stand. Avoid a surprise test at the exit, speed requirements or grinding the same easy sum to earn passage.
- **Mistakes stay local.** Moving a piece is exploration. A first incorrect committed build gets a visible hint. A second different committed miss may loosen one unfastened part on the active assembly (unlike the prototype Crossing, which loosened a previous-stage piece—campaign builds keep the penalty on the active assembly so Deck Repair's `2 + ? = 3` visual clash does not repeat). Recover by placing it correctly. Never undo an occupied home, reopen a flood, drop a passenger, remove a stone from the expedition or threaten an egg. Save after each stable change, including partial rescues.
- **Keep a session short enough to stop.** Treat one useful change and its consequence as a natural stopping point. On return, show the change, the person it helped and the next obstacle. Test pacing with the girls before assigning minutes or question quotas.

## Decisions from review

| Step | Draft 1 | Locked plan | Why |
|---|---|---|---|
| Opening | The castle goal first appeared at the end of World 2. | The millwright names the stone run and the three windows on the first screen. | The player needs a reason to go upstream before World 2. |
| F3 → C2 | The millwright brought a spare pump handle. | The mill lathe makes the pump crank after F3. | World 2 must use something the player made in World 1. |
| F3 | The "damaged" winch was never repaired. | The towline was thrown off the drum. Reseat it in F3. The raft is the mill's own. | Fixes a contradiction and explains why the raft is on the towline. |
| F4 | "Both must span the same distance." | Two ramp rails, each from a different ten-plank bundle. | Shows why there are two bundles. |
| F5 | Three families who happened to be the exact three trades. | Two homes. Pip's family is the village ferry crew (hull and rudder), plus the rope maker. Each carries its bundle from the raft. | Code review: three homes read as a quest checklist and made World 1 too long. Critique: the parts had no source material. |
| C1 + C2 | Separate overflow grate and bypass gate. | One overflow gate. The pump needs exactly four streams. | Code review: three water tasks in a row, and tight to fit at 800 × 600. |
| C2 → C3 | The lift had an unexplained motor. | The millwright belts the lift to the pump's water wheel. | Gives the lift a power source and links C2 to C3. |
| C3 | Twelve weights down to eight, next to twelve stones. | Eleven weights down to eight. | Avoids two twelves in one scene. |
| Drainage | Into a ravine below the village. | Into a sinkhole away from the valley. | Don't send flood water at the families you just rehoused. |
| S1 + S2 | Launch rail, then glider. | One glider build. | The rail had no clear reason. Removes a balance-scale picture. |
| Pilots | They brought a pattern and fittings, which played like keys. | Each pilot saved a real ferry piece: the torn rib, the clip case. | The rescue now physically fixes the ferry. |
| Boxes | Six hangar boxes that turned out to be egg-sized. | The dragon's own crested cradle boxes, carried from the caves. | A link the player carries for three worlds, not a coincidence. |
| D2 | Heating pipes from a central hearth. | Cut. | Failed the cut test, because the stones already heat each room. |
| Dragon | A parent with working wings needed a drawbridge. | The storm's cold stiffened its wing. The warm nursery thaws it. | Explains the drawbridge, and gives the ending its flight. |
| Ending | "Families" (plural), and Pip's blanket had no hatchling nearby. | One dragon family flies down to the village. Pip gives the blanket there. | Consistency. |
| Beetle | No job in the campaign. | It is the hint system and flies to the cause. | Matches "show the cause in the world first". |

## Before production

1. **Playtest the existing Lantern Crossing first (F1).** Per-child picture profiles (Who is playing?) are now built; fix the value-mapped number keys in `lantern/play.py` first. Then watch for three things. Does the child click Stage 0's pre-selected `[1, 2]` without reading `1 + 2 = 3`? Does Stage 1 (`Make 5`) lead to choosing a pair on purpose, and to a clear recovery from the gap or overhang picture? Does Deck Repair's `2 + ? = 3` clash with the four deck sections on screen? See [the audit follow-up](audit-2026-12-16/MathMine-Audit.md#follow-up-review--lantern-crossing-kingdom--classic-status-16-december-2026).
2. **Paper proof of F2 to F4.** Sketch them with a blue strip for water, string for the towline and a movable raft. Ask "How can we get those boards over here?" Then cover the gear and ask "Why isn't the raft moving?" At the end of World 1, ask "Why do we need to go to the caves?" If she can't trace the connection or answer the question, change the layout or the opening before commissioning motion. When prototyping World 2 (`C1`) in simple shapes, also verify whether ten water streams feeding a four-slot pump wheel read cleanly at 800 × 600 without text.
3. **Systems trace.** Trace both home orders and both pilot orders, including leaving after one rescue. Check the twelve stones and six boxes at every handoff and all six eggs after a reload. Make sure no repeated trip creates extra supplies or passengers.
4. **Compatibility.** Keep the Classic world keys and saves as they are. The new forest teaches addition and must not be mapped onto Classic's multiplication forest.

Animation follows the order above. Animate a World 1 beat only after its action works with simple shapes. The [production handoff](art-direction/Handoff.md) and [production guide](art-direction/Production-Guide.md) set formats and timing conventions.

## World 1 animation list

This list is for the animation chat. It follows the asset conventions in the production guide. Use a pause-aware millisecond clock, discrete authored poses and a reduced-motion branch for every item. In reduced motion, loops freeze on a readable pose and transitions become a direct state change within 100 ms.

**Already built. Reuse and don't redo:** hero idle, walk, pickup and cheer. Beetle rest, alert, hop, flight, land and follow. The crossing build beat, breakaway and repair for F1. Pennant unfurl and loop. Four-frame river water. The courtyard waterwheel in `lantern/court_art.py` is a style reference only; World 1 needs its own wheel with gears and a drum.

### Characters

| ID | Content | Timing |
|---|---|---|
| `pip.pot_idle` | Pip sitting in the cooking pot on the bank. The pot bobs 1 px and the spoon paddle dips. | 2.0 s loop |
| `pip.point` | Pip raises an arm toward the empty stilts, holds, then lowers it. | 120 ms raise, 600 ms hold, 200 ms lower |
| `pip.walk_left`, `pip.walk_right` | Four-frame walk for escorting him home and down the ramp. | One contact per tile, like the hero |
| `pip.carry_rudder` | Walk cycle carrying the rudder blade over one shoulder. | Same as walk |
| `millwright.idle`, `millwright.walk_left`, `millwright.walk_right` | Base set. She follows the hero after F1. | Like the hero |
| `millwright.point_castle` | Opening line about the cold windows. She turns and points high and far. | 160 ms turn, 800 ms hold |
| `millwright.lever` | Two-hand pull, used for the sluice and the winch. | 90 ms reach, 150 ms pull, 120 ms settle |
| `millwright.lathe` | She works the shed lathe from the turning axle. Shavings drop. A crank comes off. | 1.2 s, played once |
| `boatwright.idle`, `boatwright.walk`, `boatwright.hammer` | Pip's parent. Hammer patch strikes on the hull. | Hammer: 3 strikes, 180 ms each |
| `ropemaker.idle`, `ropemaker.walk`, `ropemaker.spin` | Spinning at the loom. A coil grows. | Spin: 4-frame loop, 1.6 s total, then hand over the coil |
| `family.walk_in` | Each family walks through its own door. The door closes. The window warms. | 300 ms door, 400 ms window glow |

### Beetle hint (new behavior, existing frames)

| ID | Content | Timing |
|---|---|---|
| `beetle.hint` | The beetle flies to the broken link, lands and pulses its glow twice. Targets: channel gap (F2), empty paddle socket (F2), thrown towline (F3), bare rail (F4), missing supports (F5), empty ferry stand. Uses the existing flight and land frames plus a glow pulse. | It triggers after 6 s of inactivity at a blocked site, once per site visit. Pulse 2 × 400 ms. Never repeats on a loop. |

### Opening and story beats

| ID | Content | Timing |
|---|---|---|
| `scene.flood_idle` | High brown flood water with drifting debris past the empty stilts. | Water: the existing 4 frames. Debris: one piece drifts every 4 to 6 s, at most two in view. |
| `scene.castle_windows` | Three dark windows on the far mountain. A static state for World 1, with a "lit" state saved for World 4. | Static |
| `scene.cave_flashes` | Two answering lantern flashes from the cave mouth after the ferry is ready. | 2 flashes, 250 ms on and 300 ms off |

### F2 · Mill channel

| ID | Content | Timing |
|---|---|---|
| `mill.trough_place` | 3 + 2 trough sections land in the channel, using the standard build beat. | Land at 300/375/450 ms, then 300/400 ms |
| `mill.channel_flow` | Water runs along the finished channel from the falls to the wheel. | 4 frames, staggered by section |
| `mill.sluice` | The sluice gate opens and closes. | 200 ms |
| `mill.rim_splash` | Water hits the bare wheel rim and splashes off. No turning. This is the "something is missing" read. | 4-frame loop |

### F3 · Waterwheel and winch

| ID | Content | Timing |
|---|---|---|
| `mill.paddle_fit` | 4 + 4 paddles leave the heap and seat in the sockets. | Two groups of four, 300 to 500 ms per group |
| `mill.wheel_turn` | The wheel turns. It ramps from still to full speed, and back down when the sluice closes. | Ramp 600 ms. Turning at 8 poses per second. |
| `mill.gear_train` | The axle turns, the small gear drives the large gear, the large gear turns the rope drum. All locked to the wheel. | Driven by the wheel's angle, not a separate clock |
| `mill.towline_reseat` | The thrown line is lifted back onto the drum. | 400 ms |
| `mill.towline_taut` | Towline goes from slack (sag) to taut (straight) as the drum takes it up. | 300 ms |
| `mill.raft_tow` | The raft travels along the river to the landing, bobbing. The wake trails behind it. | Speed tied to the drum. Bob 2 px over 1.2 s. |
| `mill.winch_disengage` | The clutch kicks out when the raft docks. The drum stops while the wheel keeps turning. | 150 ms, plus a 2 px raft bump |
| `raft.unlash` | Lashings fall away and the cargo stacks show: twenty planks, seven supports, two roof kits, two labeled bundles. | 400 ms |
| `mill.crank_handover` | After `millwright.lathe`, the crank arcs into the hero's bag like a pickup. | Pickup timing |

### F4 · High boardwalk

| ID | Content | Timing |
|---|---|---|
| `boardwalk.rail_build` | Two rails build from two bundles. Each plank lands in turn. | Standard build beat, per group |
| `boardwalk.cart_roll` | The timber cart rolls up the ramp and along the deck. Wheels turn. | 4-frame wheel loop |

### F5 · Two homes

| ID | Content | Timing |
|---|---|---|
| `home.supports_fill` | The missing supports slide in under the existing ones: 3 for Pip's loft, 4 for the treehouse. | Build beat, one tick per support |
| `home.roof_place` | The roof kit lowers and settles. | 300 ms drop, 80 ms settle |
| `home.pennant_move` | The family's pennant leaves the camp pole and unfurls on its house. | 600 ms travel, then the existing unfurl |
| `home.workshop_open` | Workshop shutters open below the house. The lamp lights. | 300 ms |

### Ferry and departure

| ID | Content | Timing |
|---|---|---|
| `ferry.hull_patch` | Boards go onto the split hull in the loft cradle (`boatwright.hammer`), then the hull slides down into the water. | 1.0 s slide, splash |
| `ferry.line_thread` | The child threads the coil through the riverside guide rings. Each ring catches. | 120 ms per ring, brass tick |
| `ferry.rudder_fit` | The rudder drops onto its pins. | 200 ms drop, 80 ms settle |
| `ferry.part_stand` | Labeled stands at the dock show an empty outline, then fill when a part is delivered early. | 200 ms |
| `ferry.board` | Hero, beetle and millwright step aboard while Pip waves from the dock. The ferry dips 2 px for each. | 150 ms per boarder |
| `ferry.haul_upstream` | The child pulls the line and the ferry moves upstream against the current. The line pull is a loop. | 4-frame pull loop. Ferry travel uses the scene clock. |

**Not in World 1.** No animation that removes a finished home, part or passenger. Misses may loosen only an unfastened part on the active assembly, using the existing breakaway beat.
