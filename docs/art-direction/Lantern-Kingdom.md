# The Lantern Kingdom

**Archived pitch.** For the current design review, start with [the four-world rescue plan](../Campaign-Plan.md). The courtyard remains a visual prototype. Its project order, immediate castle reveal and early egg reward are retired as campaign targets.

**Campaign pitch · 16 December 2026 · proposed expansion**  
The [playable courtyard](MathMine-Kingdom.mp4) now follows the bridge in the source build. See [handoff entry 06](Handoff.md) for implemented features. This pitch and illustration still include future campaign ideas.

![A late-game festival in the kingdom the player has built](lantern-kingdom.png)

## The promise

“I built that castle. Want to see where my dragon sleeps?” The player should have an answer that differs from her sister's. Keep the crossing as the tutorial. Let the child choose what the world becomes, discover how a new structure works and find a reason to revisit something built earlier.

## The next ten minutes

These are pacing hypotheses. Let the child stop and resume at any point.

1. **Reveal.** At the far bank, the beetle lights an overgrown arch. Follow it to a moonlit clearing. Show the outline of a ruined castle, a stump, a dry stream and one intact room. The player's pennant is already flying. The room is theirs to furnish immediately.
2. **Choose.** A squirrel points up at a hollow tree. An otter rolls a wooden wheel to the dry stream. Preview what each project does on focus. Both stay available, with no cost for changing course.
3. **Act.** Use one of the two physical puzzles below. Change the landscape after each successful action. Leave mistakes editable. Give the player control again as soon as placement settles.
4. **Explore.** Let the player enjoy the new route without a question at every step. The canopy has a gliding seed ride. The mill opens a crystal grotto with musical stones. A short trail in either leads to the same dragon egg. The second route supplies a choice of nest decoration instead of another copy of the egg.
5. **Return.** The child chooses a nest site in the castle room. The egg rocks, cracks and hatches during play. Let her name the dragon and choose its first trick. Checkpoint the choice. On the next visit the dragon leads her to the unbuilt project or curls up beside the nest if she wants to decorate.

## What changes when a child builds

| Project | Actual decision | Playable consequence |
|---|---|---|
| Treehouse grove | Place seed clusters to fill 6 spaces. Later arrange 12 saplings as 2 × 6 or 3 × 4. | Trees grow in the chosen shape. The long grove spans a gap, the compact grove surrounds a secret clearing. A rope lift leads to a treehouse and a glide back home. |
| Mill and grotto | Slide a gate to send 3 of 8 water units down one channel. See 5 remain. Later share 12 among 3 basins. | Water visibly changes course. The wheel turns, the cave door lifts and lily pads create a shortcut. |
| Castle wings | Fit rooms to a footprint. For length 10, use 6 + 4 or 5 + 5. Show both blueprints and let the player rearrange later. | The first plan makes a long dragon roost and a study, the second makes twin studios. Furnish and visit both. |
| Sky observatory | Rotate mirror groups to light constellations. Use repeated addition or equal groups for the same lights. | Ride the lift to a star map. Pick a destination for a short dragon flight over completed builds. |
| Lantern festival | Place lights along paths the child actually opened. Let her choose the color pattern, route and guests. | Villagers walk the paths, the mill powers the lights and the dragon lights the tower. Save a before-and-after view. Let the child replay the festival. |

**Avoid a single correct layout.** Accept equivalent solutions and make the visible results different. Never withhold the dragon or a core district because a child uses counting support. For a beginner, show pips and one-to-one sockets. For a fluent player, use a missing quantity or two constraints. Keep the same spectacle. Record guided and independent solutions separately under the profile. No penalty for time away, pet neglect, daily obligation or forced grinding.

## Milestone order for implementation

* **K0 · Separate player worlds.** Complete profile isolation before persisting the kingdom. Preserve both existing saves and explicitly assign the existing crossing checkpoint once. Add a versioned world record per profile for route states, layout IDs, decorations, unique rewards, egg state, companion choices and festival state. Save each permanent change atomically. Re-enter from a safe landmark. Use stable event IDs so replaying a scene cannot duplicate a reward.
* **K1 · Prove the return trip.** Start from the crossing's saved completion flag. Add a destination interaction and a way back. Block out the courtyard, both functional route previews, one simple playable puzzle per route and one shared nest reveal. Keep the game logic independent of the render layer. Reuse the input, mute and reduced-motion settings. Prototype only the first meaningful choice before authoring castle interiors at scale.
* **K2 · Build for ownership.** Add rearrangeable rooms, nest styles, two structurally different grove layouts, the mill shortcut and the dragon's first trick. Preserve player placement and keep paths traversable after edits. No forced overwrite of a design.
* **K3 · Earn the panorama.** Integrate the observatory and festival after the children have returned voluntarily. Compose the overview from the saved world. The concept painting is a mood and lighting target. Render the child's actual roof colors, forest layout, flag, channels, villagers and dragon.

**Animation beats.** Stagger sprouting groups by 120 ms, keep the unit count visible as trunks grow, then reveal the lift. Send one bead per unit through gates before starting continuous flow. On hatch, pause after a single tap, let the child touch the shell, then have the dragon copy the beetle's head tilt. For reduced motion show settled states with a bright outline and keep every choice available.

**K1 verification.** Exercise both build orders, switching projects midway, replay after reward, closing during the hatch, save/reload, two profiles, muted audio and reduced motion. A wrong choice keeps placed units editable. A child can return to the crossing from every unlocked area. Ask each child to show what she changed, explain one quantity in her own words and choose what to do next. Record whether she returns to play with a finished structure. If she only looks for another question, improve the structure's play value before expanding.
