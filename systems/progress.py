"""One player's progress through the Classic worlds, and how it is stored."""
from player.inventory import Inventory
from settings import INVENTORY_MAX
from systems.blueprint import BIOME_TEMPLATES, Blueprint
from systems.difficulty import AdaptiveDifficulty
from systems.portal import PortalSystem
from world.biomes import BIOME_ORDER, BIOMES

VERSION = 3
HISTORY = 200


class World:
    """Everything that stays put in a world while the player is elsewhere."""

    def __init__(self):
        self.index = -1  # position in the world's blueprint list
        self.blueprint = None
        self.bag = Inventory()
        self.field = []  # stones on the ground: id, value, tier, col, row
        self.portal = PortalSystem()
        self.difficulty = AdaptiveDifficulty()
        self.done = False

    def serialize(self):
        return {
            'index': self.index,
            'blueprint': self.blueprint.serialize() if self.blueprint else None,
            'bag': self.bag.serialize(),
            'field': self.field,
            'portal': self.portal.serialize(),
            'difficulty': self.difficulty.serialize(),
            'done': self.done,
        }

    @classmethod
    def deserialize(cls, data):
        world = cls()
        world.index = int(data.get('index', -1))
        if data.get('blueprint'):
            world.blueprint = Blueprint.deserialize(data['blueprint'])
        world.bag.deserialize(data.get('bag', [])[:INVENTORY_MAX])
        world.field = [
            {'id': str(s['id']), 'value': int(s['value']), 'tier': int(s['tier']),
             'col': int(s['col']), 'row': int(s['row'])}
            for s in data.get('field', [])]
        world.portal.deserialize(data.get('portal', {}))
        world.difficulty.deserialize(data.get('difficulty', {}))
        world.done = bool(data.get('done', False))
        return world


class Progress:
    """Score, unlocks, finished builds and the state of each world."""

    def __init__(self):
        self.score = 0
        self.biome = 'hub'
        self.tile = None  # (col, row), or None for the world's start
        self.unlocked = [BIOME_ORDER[0]]
        self.completed = []
        self.worlds = {key: World() for key in BIOME_ORDER}
        self.history = []

    def record(self, operation, fact, tier, first_try, assisted):
        """Keep evidence of how each part was solved, for later tuning."""
        self.history.append({'op': operation, 'fact': fact, 'tier': tier,
                             'first_try': first_try, 'assisted': assisted})
        self.history = self.history[-HISTORY:]

    def finish_world(self, biome):
        """Mark biome done once its portal is full and something is built.

        Only the world right after it opens. Returns True the first time.
        """
        world = self.worlds[biome]
        built = {t['id'] for t in BIOME_TEMPLATES[biome]} & set(self.completed)
        if world.done or not built or not world.portal.is_ready():
            return False
        world.done = True
        successor = self.next_world(biome)
        if successor and successor not in self.unlocked:
            self.unlocked.append(successor)
        return True

    @staticmethod
    def next_world(biome):
        i = BIOME_ORDER.index(biome) + 1
        return BIOME_ORDER[i] if i < len(BIOME_ORDER) else None

    @staticmethod
    def previous_world(biome):
        i = BIOME_ORDER.index(biome)
        return BIOME_ORDER[i - 1] if i else None

    def serialize(self):
        return {
            'version': VERSION,
            'score': self.score,
            'biome': self.biome,
            'tile': self.tile,
            'unlocked_biomes': self.unlocked,
            'completed_blueprints': self.completed,
            'worlds': {key: w.serialize() for key, w in self.worlds.items()},
            'history': self.history,
        }

    @classmethod
    def deserialize(cls, data):
        """Rebuild from a save of version 2 or 3. Raises if it is malformed."""
        version = data.get('version')
        if version not in (2, VERSION):
            raise ValueError(f'unknown save version {version}')
        progress = cls()
        progress.score = int(data.get('score', 0))
        progress.completed = [str(b) for b in data.get('completed_blueprints', [])]
        saved = set(data.get('unlocked_biomes', [])) | {BIOME_ORDER[0]}
        progress.unlocked = [b for b in BIOME_ORDER if b in saved]
        biome = data.get('biome', 'hub')
        if biome not in BIOMES:
            raise ValueError(f'unknown world {biome}')
        progress.biome = biome
        if version == 2:
            progress._read_v2(data)
        else:
            if data.get('tile'):
                col, row = data['tile']
                progress.tile = int(col), int(row)
            for key, world in data.get('worlds', {}).items():
                if key in progress.worlds:
                    progress.worlds[key] = World.deserialize(world)
            progress.history = list(data.get('history', []))[-HISTORY:]
        return progress

    def _read_v2(self, data):
        """Version 2 kept one shared bag, portal and tier for the last world."""
        from settings import TILE_SIZE
        pos = data.get('player', {})
        if 'x' in pos and 'y' in pos:
            self.tile = int(pos['x']) // TILE_SIZE, int(pos['y']) // TILE_SIZE
        for key in BIOME_ORDER:
            self.worlds[key].done = self.next_world(key) in self.unlocked
        if self.biome == 'hub':
            return
        blueprint = data.get('blueprint_progress')
        ids = [t['id'] for t in BIOME_TEMPLATES[self.biome]]
        done = self.worlds[self.biome].done
        self.worlds[self.biome] = World.deserialize({
            'index': ids.index(blueprint['id']) if blueprint else -1,
            'blueprint': blueprint,
            'bag': data.get('inventory', []),
            'portal': data.get('portal', {}),
            'difficulty': data.get('difficulty', {}),
            'done': done,
        })
