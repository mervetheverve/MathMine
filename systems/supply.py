"""Stone supply: which stones can solve a slot, and where new ones may land.

A stone is anything with .value and .uid (a bag item or a NumberBlock).
"""
import random
from itertools import permutations

from systems.crafting import compute
from world.tilemap import TILE_FLOOR, TILE_PORTAL, TILE_STATION

MAX_FIELD = 14
DISTRACTORS = 2


def find_pair(stones, operation, target):
    """First ordered pair of different stones that makes target, or None."""
    for a, b in permutations(stones, 2):
        if compute(a.value, b.value, operation) == target:
            return a, b
    return None


def plan_restock(bag, field, slots, operation, difficulty):
    """Decide the smallest field change that keeps every open slot solvable.

    Returns (stones to remove from the field, [(value, tier), ...] to add).
    Stones already in the bag or on the ground are used before adding any.
    """
    reserved, add = set(), []
    for slot in slots:
        free = [s for s in (*bag, *field) if s.uid not in reserved]
        pair = find_pair(free, operation, slot.target)
        if pair:
            reserved.update(s.uid for s in pair)
            continue
        missing = list(difficulty.generate_pair_for_target(
            slot.target, operation, slot.tier))
        for stone in free:
            if stone.value in missing:
                missing.remove(stone.value)
                reserved.add(stone.uid)
        add += [(value, slot.tier) for value in missing]

    spare = [s for s in field if s.uid not in reserved]
    for _ in range(DISTRACTORS - len(spare)):
        add.append((difficulty.generate_distractor(operation),
                    difficulty.current_tier))
    overflow = max(0, len(field) + len(add) - MAX_FIELD)
    return spare[:overflow], add


def reachable(tilemap, start):
    """Every tile the player can walk to from start."""
    seen, todo = {start}, [start]
    while todo:
        col, row = todo.pop()
        for tile in ((col + 1, row), (col - 1, row), (col, row + 1), (col, row - 1)):
            if tile not in seen and not tilemap.is_wall(*tile):
                seen.add(tile)
                todo.append(tile)
    return seen


def spawn_tiles(tilemap, start, taken):
    """Shuffled reachable floor tiles for new stones, roomy ones first."""
    near_fixture = set()
    for kind, reach in ((TILE_PORTAL, range(-1, 3)), (TILE_STATION, range(-1, 2))):
        for col, row in tilemap.find_all_tiles(kind):
            near_fixture |= {(col + dc, row + dr) for dc in reach for dr in reach}

    def cramped(tile):
        col, row = tile
        return (tile in near_fixture
                or abs(col - start[0]) + abs(row - start[1]) <= 2
                or any(tilemap.is_wall(col + dc, row + dr)
                       for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1))))

    tiles = [t for t in reachable(tilemap, start)
             if tilemap.get_tile(*t) == TILE_FLOOR and t not in taken and t != start]
    random.shuffle(tiles)
    return sorted(tiles, key=cramped)


def drop_tile(tilemap, start, taken):
    """Closest free floor tile to put a stone down on, or None."""
    tiles = [t for t in reachable(tilemap, start)
             if tilemap.get_tile(*t) == TILE_FLOOR and t not in taken and t != start]
    return min(tiles, default=None,
               key=lambda t: (abs(t[0] - start[0]) + abs(t[1] - start[1]), t))
