"""MathCraft - Main game entry point."""
import sys
import pygame

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TILE_SIZE,
)
from states import GameState
from player.player import Player
from player.inventory import Inventory
from world.tilemap import Camera, TILE_SPAWN, TILE_PORTAL, TILE_STATION
from world.biomes import (
    BIOMES, HUB_PORTAL_BIOMES,
    create_tilemap, get_next_biome,
)
from world.entities import NumberBlock, CraftingStation, Portal, HintStone
from systems.blueprint import BIOME_TEMPLATES, create_blueprint_from_template
from systems.crafting import SYMBOLS, fact
from systems.feedback import FeedbackData, coach, explain_invalid, guide
from systems.progress import Progress
from systems.supply import drop_tile, find_pair, plan_restock, reachable, spawn_tiles
from systems.save import SaveManager
from systems.sounds import SoundManager
from systems.particles import ParticleSystem
from ui.hud import HUD
from ui.crafting_ui import CraftingUI
from ui.blueprint_ui import BlueprintUI
from ui.feedback_ui import FeedbackUI
from ui.menu import MenuUI

# Biome portal colors for hub display
_BIOME_PORTAL_COLORS = {
    'stacklands': (106, 190, 48),
    'crumble_caves': (120, 100, 85),
    'factor_forest': (58, 120, 50),
    'dividing_desert': (218, 190, 130),
}


class Game:
    """Main game class - orchestrates all systems."""

    def __init__(self, save_path='saves/save.json'):
        pygame.init()
        pygame.display.set_caption('MathCraft')
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = GameState.TITLE

        # Systems
        self.save_manager = SaveManager(save_path)
        self.sound = SoundManager()
        self.sound.init()
        self.particles = ParticleSystem()

        # UI
        self.hud = HUD()
        self.crafting_ui = CraftingUI()
        self.blueprint_ui = BlueprintUI()
        self.feedback_ui = FeedbackUI()
        self.menu_ui = MenuUI()

        # Game state
        self.current_biome = 'hub'
        self.progress = Progress()
        self.confirm_new = False
        self.after_feedback = GameState.PLAYING

        # World objects (set up in load_biome)
        self.tilemap = None
        self.camera = None
        self.player = None
        self.blocks_group = pygame.sprite.Group()
        self.stations_group = pygame.sprite.Group()
        self.portals_group = pygame.sprite.Group()
        self.hints_group = pygame.sprite.Group()
        self.portal_entity = None
        self.hub_portals = []  # list of Portal entities in hub

        # Interaction prompts
        self.near_station = False
        self.near_portal = False
        self.near_hub_portal = None  # the hub portal entity we're near
        self.prompt_font = pygame.font.SysFont('arial', 18, bold=True)

        # Hint stone (spawned near station when struggling)
        self.hint_stone = None

    @property
    def world(self):
        """Saved state of the current world. The hub has none."""
        return self.progress.worlds.get(self.current_biome)

    @property
    def difficulty(self):
        return self.world.difficulty

    @property
    def portal_system(self):
        return self.world.portal

    @property
    def current_blueprint(self):
        return self.world.blueprint if self.world else None

    @property
    def operation(self):
        return BIOMES[self.current_biome]['operations'][0]

    @property
    def score(self):
        return self.progress.score

    def load_biome(self, biome_key, tile=None):
        """Load a biome as it was left. Starts at tile if it is walkable."""
        self._remember_field()
        self.current_biome = biome_key
        biome_data = BIOMES[biome_key]

        # Create tilemap
        self.tilemap = create_tilemap(biome_key)
        self.camera = Camera(self.tilemap.pixel_width, self.tilemap.pixel_height)

        # Find spawn point
        spawn = self.tilemap.find_tile(TILE_SPAWN)
        spawn = spawn or (3, 3)
        if tile not in reachable(self.tilemap, spawn):
            tile = spawn
        col, row = tile

        # Create player
        if self.player is None:
            self.player = Player(col * TILE_SIZE, row * TILE_SIZE)
        else:
            self.player.set_grid_pos(col, row)
        self.player.inventory = self.world.bag if self.world else Inventory()

        # Clear old entities
        self.blocks_group.empty()
        self.stations_group.empty()
        self.portals_group.empty()
        self.hints_group.empty()
        self.hint_stone = None
        self.portal_entity = None
        self.hub_portals = []
        self.near_hub_portal = None

        if biome_key == 'hub':
            self._load_hub()
        else:
            self._load_gameplay_biome(biome_data, biome_key)

    def _load_hub(self):
        """Set up the hub with 4 portal doors."""
        # Find all portal tiles, sort by (row, col) for consistent assignment
        portal_tiles = self.tilemap.find_all_tiles(TILE_PORTAL)
        portal_tiles.sort(key=lambda t: (t[1], t[0]))  # sort by row then col

        for i, (col, row) in enumerate(portal_tiles):
            if i < len(HUB_PORTAL_BIOMES):
                dest = HUB_PORTAL_BIOMES[i]
                is_locked = dest not in self.progress.unlocked
                biome_name = BIOMES[dest]['name']
                portal_color = _BIOME_PORTAL_COLORS.get(dest)
                portal = Portal(
                    col * TILE_SIZE - TILE_SIZE // 2,
                    row * TILE_SIZE - TILE_SIZE // 2,
                    dest,
                    locked=is_locked,
                    label=biome_name,
                    portal_color=portal_color,
                )
                if not is_locked:
                    portal.charge_current = portal.charge_max
                    portal._render()
                self.hub_portals.append(portal)
                self.portals_group.add(portal)

    def _load_gameplay_biome(self, biome_data, biome_key):
        """Set up a regular gameplay biome with station, portal, blocks."""
        operation = biome_data['operations'][0]

        # Spawn crafting station(s)
        station_tiles = self.tilemap.find_all_tiles(TILE_STATION)
        for col, row in station_tiles:
            station = CraftingStation(col * TILE_SIZE, row * TILE_SIZE,
                                      operation)
            self.stations_group.add(station)

        # Spawn portal back to hub
        portal_tile = self.tilemap.find_tile(TILE_PORTAL)
        if portal_tile:
            dest = get_next_biome(biome_key)
            self.portal_entity = Portal(
                portal_tile[0] * TILE_SIZE - TILE_SIZE // 2,
                portal_tile[1] * TILE_SIZE - TILE_SIZE // 2,
                dest
            )
            self.portal_entity.charge_current = self.portal_system.charge
            self.portal_entity._render()
            self.portals_group.add(self.portal_entity)

        for stone in self.world.field:
            self._add_stone((stone['col'], stone['row']), stone['value'],
                            stone['tier'], stone['id'])
        if not self.current_blueprint or self.current_blueprint.is_complete():
            self._load_next_blueprint()
        self._restock()
        if self.current_blueprint.misses > 2:
            self._show_hint_stone()

    def _load_next_blueprint(self):
        """Load this world's next blueprint with targets for its difficulty."""
        templates = BIOME_TEMPLATES[self.current_biome]
        self.world.index = (self.world.index + 1) % len(templates)
        self.world.blueprint = create_blueprint_from_template(
            templates[self.world.index], self.difficulty, self.operation)

    def _add_stone(self, tile, value, tier, uid=None):
        col, row = tile
        self.blocks_group.add(NumberBlock(
            col * TILE_SIZE + 3, row * TILE_SIZE + 3, value, tier, uid))

    def _restock(self):
        """Add only the stones needed to keep every open slot solvable."""
        start = self.player.grid_col, self.player.grid_row
        tiles = reachable(self.tilemap, start)
        for block in list(self.blocks_group):
            if block.tile in tiles:
                tiles.remove(block.tile)  # one stone per tile
            else:
                block.kill()
        remove, add = plan_restock(
            self.player.inventory.items, list(self.blocks_group),
            [s for s in self.current_blueprint.slots if not s.filled],
            self.operation, self.difficulty)
        for block in remove:
            block.kill()
        spots = spawn_tiles(self.tilemap, start, {b.tile for b in self.blocks_group})
        for tile, (value, tier) in zip(spots, add):
            self._add_stone(tile, value, tier)

    def _remember_field(self):
        """Copy the stones on the ground into the world's saved state."""
        if self.world:
            self.world.field = [
                {'id': b.uid, 'value': b.value, 'tier': b.tier,
                 'col': b.tile[0], 'row': b.tile[1]} for b in self.blocks_group]

    def _solution(self):
        """A pair that solves the current slot, from the bag if possible."""
        target = self.current_blueprint.get_next_target()
        bag = self.player.inventory.items
        return (find_pair(bag, self.operation, target)
                or find_pair([*bag, *self.blocks_group], self.operation, target))

    def _show_hint_stone(self):
        """Spawn or update a hint stone near the crafting station."""
        pair = self._solution()
        if not pair:
            return
        target = self.current_blueprint.get_next_target()
        hint_text = (f"Need {target}?  Try {pair[0].value} "
                     f"{SYMBOLS[self.operation]} {pair[1].value}")

        if self.hint_stone:
            self.hint_stone.set_hint(hint_text)
            self.hint_stone.set_visible(True)
        else:
            # Place near the first crafting station
            station_tiles = self.tilemap.find_all_tiles(TILE_STATION)
            if station_tiles:
                sc, sr = station_tiles[0]
                hx = (sc + 1) * TILE_SIZE + 2
                hy = sr * TILE_SIZE + 2
            else:
                hx, hy = 160, 160
            self.hint_stone = HintStone(hx, hy, hint_text)
            self.hints_group.add(self.hint_stone)

    def _hide_hint_stone(self):
        """Hide the hint stone."""
        if self.hint_stone:
            self.hint_stone.set_visible(False)

    def _drop_block(self, index):
        """Put one stone down on the closest free tile."""
        inventory = self.player.inventory
        if not 0 <= index < inventory.count():
            return
        tile = drop_tile(self.tilemap, (self.player.grid_col, self.player.grid_row),
                         {b.tile for b in self.blocks_group})
        if tile:
            item = inventory.remove(index)
            self._add_stone(tile, item.value, item.tier, item.uid)
            self.sound.play('pickup')

    def new_game(self):
        """Start a new game. An earlier save is set aside, not erased."""
        try:
            self.save_manager.archive()
        except OSError as e:
            print(f'Could not set the old save aside: {e}')
            self.save_manager.notice = 'Could not start over. Your old game is safe.'
            return
        self._start(Progress())

    def continue_game(self):
        """Load the saved game, or stay on the title screen and say why not."""
        progress = self.save_manager.load(Progress.deserialize)
        if progress:
            self._start(progress)

    def _start(self, progress):
        self.blocks_group.empty()
        self.current_biome = 'hub'
        self.progress = progress
        self.player = None
        self.load_biome(progress.biome, progress.tile)
        self.state = GameState.PLAYING
        self.blueprint_ui.visible = False

    def save_game(self):
        """Save current game state."""
        self._remember_field()
        self.progress.biome = self.current_biome
        self.progress.tile = self.player.grid_col, self.player.grid_row
        return self.save_manager.save(self.progress.serialize())

    def run(self):
        """Main game loop."""
        while self.running:
            self.clock.tick(FPS)
            self._handle_events()
            self._update()
            self._draw()
        pygame.quit()
        sys.exit()

    def _handle_events(self):
        """Process all input events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.state != GameState.TITLE and self.player:
                    self.save_game()
                self.running = False
                return

            if self.state == GameState.TITLE:
                self._handle_title_event(event)
            elif self.state == GameState.PLAYING:
                self._handle_playing_event(event)
            elif self.state == GameState.CRAFTING:
                self._handle_crafting_event(event)
            elif self.state == GameState.FEEDBACK:
                self.feedback_ui.handle_event(event)
            elif self.state == GameState.PAUSED:
                self._handle_pause_event(event)

    def _handle_title_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            action = self.menu_ui.handle_click(event.pos)
            if action == 'new_game':
                if self.save_manager.has_save() and not self.confirm_new:
                    self.confirm_new = True
                    return
                self.new_game()
            elif action == 'continue':
                self.continue_game()
            self.confirm_new = False

    def _handle_playing_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state = GameState.PAUSED
            elif event.key == pygame.K_b:
                self.blueprint_ui.toggle()
            elif event.key == pygame.K_d:
                self._drop_block(self.player.inventory.count() - 1)
            elif pygame.K_1 <= event.key <= pygame.K_8:
                self._drop_block(event.key - pygame.K_1)
            elif event.key in (pygame.K_e, pygame.K_SPACE):
                if self.current_biome == 'hub':
                    if self.near_hub_portal and not self.near_hub_portal.locked:
                        self._travel(self.near_hub_portal.destination)
                elif self.near_station:
                    self._open_tray()
                elif self.near_portal:
                    self._travel('hub')

    def _travel(self, biome):
        """Change worlds. The one left behind keeps its project and stones."""
        self.load_biome(biome)
        self.save_game()

    def _open_tray(self):
        self.crafting_ui.reset()
        self.crafting_ui.selected_op = self.operation
        self._restock()
        blueprint = self.current_blueprint
        if blueprint.misses > 2:  # the stones in reach may have changed
            blueprint.advice = guide(self._solution(), self.player.inventory.items,
                                     self.operation, blueprint.get_next_target())
        self.state = GameState.CRAFTING

    def _handle_crafting_event(self, event):
        operations = BIOMES[self.current_biome]['operations']
        result = self.crafting_ui.handle_event(
            event, self.player.inventory, operations)

        if result == 'close':
            self.state = GameState.PLAYING
        elif result == 'submit':
            self._submit()

    def _submit(self):
        """Commit the chosen stones. A miss only ever changes the advice."""
        blueprint = self.current_blueprint
        items = [self.player.inventory.items[i]
                 for i in self.crafting_ui.selected_blocks]
        values = [item.value for item in items]
        if len(items) < 2:
            blueprint.advice = 'Pick two stones first, then press Enter.'
        elif self.crafting_ui.result is None:
            blueprint.advice = explain_invalid(values, self.operation)
        elif self.crafting_ui.result == blueprint.get_next_target():
            self._build_part(items, fact(values, self.operation))
        else:
            if blueprint.miss(fact(values, self.operation)):
                self.difficulty.record_incorrect()
                self.sound.play('wrong')
            blueprint.advice = coach(self.crafting_ui.result, blueprint, self._solution(),
                                     self.player.inventory.items, self.operation)
            if blueprint.misses > 2:
                self._show_hint_stone()

    def _build_part(self, items, equation):
        """Use the stones, reward the slot once and set up the next one."""
        blueprint = self.current_blueprint
        slot = blueprint.next_slot()
        assisted = blueprint.misses > 2
        for item in items:
            self.player.inventory.items.remove(item)
        # Parts loosened in older saves were already paid for.
        if not slot.credited:
            slot.credited = True
            self.progress.score += 10 * slot.tier
            self.portal_system.add_charge(slot.tier)
            self.difficulty.record_correct(equation, assisted)
            self.progress.record(self.operation, equation, slot.tier,
                                 blueprint.misses == 0, assisted)
        praise = FeedbackData('Correct!', f'The {slot.label} is built.')
        blueprint.fill(slot)
        self._hide_hint_stone()
        self.sound.play('correct')

        if blueprint.is_complete():
            praise = FeedbackData(f'{blueprint.name} finished!')
            self.progress.completed.append(blueprint.bp_id)
            self.progress.score += 50
            self.sound.play('blueprint_complete')
            self._load_next_blueprint()
        if self.progress.finish_world(self.current_biome):
            successor = self.progress.next_world(self.current_biome)
            praise = FeedbackData(
                'World complete!',
                f"{BIOMES[successor]['name']} is open. Take the portal home." if successor
                else 'You finished every world. Keep building if you like!')
        if self.portal_entity:
            self.portal_entity.charge_current = self.portal_system.charge
            self.portal_entity._render()
        self._restock()

        self.crafting_ui.reset()
        self.crafting_ui.selected_op = self.operation
        self.crafting_ui.flash('success')
        self.after_feedback = (GameState.CRAFTING if self.player.inventory.count() >= 2
                               else GameState.PLAYING)
        self.feedback_ui.show(praise)
        self.state = GameState.FEEDBACK
        self.save_game()

    def _handle_pause_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.state = GameState.PLAYING
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            action = self.menu_ui.handle_click(event.pos)
            if action == 'resume':
                self.state = GameState.PLAYING
            elif action == 'save_quit':
                self.save_game()
                self.state = GameState.TITLE

    def _update(self):
        """Update game state."""
        if self.state == GameState.PLAYING:
            keys = pygame.key.get_pressed()
            self.player.update(keys, self.tilemap)
            self.camera.update(self.player)

            # Check block pickup (not in hub)
            if self.current_biome != 'hub':
                here = self.player.grid_col, self.player.grid_row
                for block in list(self.blocks_group):
                    if block.tile == here and self.player.inventory.add(
                            block.value, block.tier, block.uid):
                        # Sparkle effect at block center
                        self.particles.emit_sparkle(
                            block.rect.centerx, block.rect.centery)
                        block.kill()
                        self.sound.play('pickup')

            # Check proximity to crafting station
            self.near_station = False
            player_rect = self.player.rect
            for station in self.stations_group:
                dist = ((player_rect.centerx - station.rect.centerx) ** 2 +
                        (player_rect.centery - station.rect.centery) ** 2) ** 0.5
                if dist < TILE_SIZE * 2:
                    self.near_station = True
                    break

            if self.current_biome == 'hub':
                self._update_hub_portals()
            else:
                self._update_biome_portal()

            # Update particles
            self.particles.update()

        elif self.state == GameState.FEEDBACK:
            if not self.feedback_ui.update():
                self.state = self.after_feedback

    def _update_hub_portals(self):
        """Check proximity to hub portals that SPACE can enter."""
        player_rect = self.player.rect
        self.near_hub_portal = None
        for portal in self.hub_portals:
            dist = ((player_rect.centerx - portal.rect.centerx) ** 2 +
                    (player_rect.centery - portal.rect.centery) ** 2) ** 0.5
            if dist < TILE_SIZE * 2.5:
                self.near_hub_portal = portal
                break

    def _update_biome_portal(self):
        """Check proximity to biome portal that SPACE can take home."""
        self.near_portal = False
        if self.portal_entity:
            player_rect = self.player.rect
            dist = ((player_rect.centerx - self.portal_entity.rect.centerx) ** 2 +
                    (player_rect.centery - self.portal_entity.rect.centery) ** 2) ** 0.5
            self.near_portal = dist < TILE_SIZE * 2.5

    def _draw(self):
        """Render everything."""
        self.screen.fill((0, 0, 0))

        if self.state == GameState.TITLE:
            self.menu_ui.draw_title(self.screen,
                                    self.save_manager.has_save(),
                                    self.confirm_new, self.save_manager.notice)

        elif self.state in (GameState.PLAYING, GameState.CRAFTING,
                            GameState.FEEDBACK, GameState.PAUSED):
            # Draw world
            self.tilemap.draw(self.screen, self.camera)

            # Draw entities (back to front by y position)
            all_drawables = []
            for block in self.blocks_group:
                all_drawables.append(block)
            for station in self.stations_group:
                all_drawables.append(station)
            for portal in self.portals_group:
                all_drawables.append(portal)
            for hint in self.hints_group:
                all_drawables.append(hint)
            all_drawables.append(self.player)

            # Sort by y position for correct overlap
            all_drawables.sort(key=lambda e: e.rect.bottom)
            for entity in all_drawables:
                entity.draw(self.screen, self.camera)

            # Particles (after entities, before UI)
            self.particles.draw(self.screen, self.camera)

            # Interaction prompts
            if self.current_biome == 'hub':
                if self.near_hub_portal and self.state == GameState.PLAYING:
                    p = self.near_hub_portal
                    if p.locked:
                        before = BIOMES[Progress.previous_world(p.destination)]['name']
                        self._draw_prompt(f'Finish {before} first')
                    else:
                        self._draw_prompt(f'SPACE: Enter {p.label}')
            else:
                if self.near_station and self.state == GameState.PLAYING:
                    prompt = 'SPACE: Craft'
                    if self.player.inventory.count() > 0:
                        prompt += '   D: Drop block'
                    self._draw_prompt(prompt)
                elif self.near_portal and self.state == GameState.PLAYING:
                    if self.world.done:
                        self._draw_prompt('World complete!   SPACE: Go home')
                    else:
                        pct = int(self.portal_system.get_charge_ratio() * 100)
                        self._draw_prompt(f'Portal: {pct}% charged   SPACE: Go home')
                elif (self.state == GameState.PLAYING
                      and self.player.inventory.is_full()
                      and any(b.tile == (self.player.grid_col, self.player.grid_row)
                              for b in self.blocks_group)):
                    self._draw_prompt('Bag full! Press 1 to 8 to put a stone down')

            # HUD
            biome_name = BIOMES[self.current_biome]['name']
            self.hud.draw(self.screen, self.player.inventory,
                          self.score, biome_name, self.current_blueprint)

            # Blueprint / Objective UI
            if self.current_biome != 'hub':
                self.blueprint_ui.draw(self.screen, self.current_blueprint)
                if not self.blueprint_ui.visible:
                    self.blueprint_ui.draw_objective_banner(
                        self.screen, self.current_blueprint)

            # Overlay states
            if self.state == GameState.CRAFTING:
                operations = BIOMES[self.current_biome]['operations']
                self.crafting_ui.draw(self.screen, self.player.inventory,
                                     self.current_blueprint, operations)

            if self.state == GameState.FEEDBACK:
                self.feedback_ui.draw(self.screen)

            if self.state == GameState.PAUSED:
                self.menu_ui.draw_pause(self.screen)
            if self.save_manager.notice:
                self._draw_label(self.save_manager.notice, SCREEN_WIDTH // 2, 100)

        pygame.display.flip()

    def _draw_prompt(self, text):
        """Draw an interaction prompt above the player."""
        x, y = self.camera.apply_pos(
            self.player.rect.centerx, self.player.rect.top - 35)
        self._draw_label(text, x, y)

    def _draw_label(self, text, x, y):
        """Draw centered text on a dark strip, kept on screen."""
        label = self.prompt_font.render(text, True, (255, 255, 255))
        half = label.get_width() // 2 + 8
        x = max(half, min(x, SCREEN_WIDTH - half))
        bg = pygame.Surface((half * 2, 28), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 160))
        self.screen.blit(bg, (x - half, y - 4))
        self.screen.blit(label, (x - half + 8, y))


def start(saves='saves', args=()):
    """Pick a player, then run the crossing or the Classic worlds."""
    from lantern.play import run
    from systems.profiles import Profiles
    from ui.profile_ui import choose_profile
    if '--kingdom-demo' in args and run(kingdom_demo=True) != 'classic':
        return
    profile = choose_profile(Profiles(saves))
    if not profile:
        return
    if {'--classic', '--kingdom-demo'} & set(args) or run(profile.lantern) == 'classic':
        Game(str(profile.classic)).run()


if __name__ == '__main__':
    start(args=sys.argv[1:])
    pygame.quit()
