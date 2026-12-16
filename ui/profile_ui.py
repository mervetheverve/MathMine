"""Who is playing? Picture cards shown before the game starts."""
import math
import pygame

from settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH
from systems.profiles import NAME_LIMIT

INK = (25, 30, 40)
CARD = (52, 60, 78)
CREAM = (246, 238, 214)
GOLD = (255, 220, 100)
COLORS = {'star': (255, 214, 90), 'moon': (186, 200, 255), 'heart': (255, 128, 140),
          'leaf': (120, 210, 120), 'fish': (90, 200, 220), 'sun': (255, 170, 80)}


def draw_picture(surface, picture, center, r):
    """Simple shapes, different in outline as well as color."""
    x, y = center
    color = COLORS[picture]

    def ray(i, n, radius, turn=-math.pi / 2):
        a = turn + i * math.tau / n
        return x + radius * math.cos(a), y + radius * math.sin(a)

    if picture == 'star':
        pygame.draw.polygon(surface, color,
                            [ray(i, 10, r if i % 2 == 0 else r * .45) for i in range(10)])
    elif picture == 'moon':
        shape = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
        pygame.draw.circle(shape, color, (r, r), r)
        pygame.draw.circle(shape, (0, 0, 0, 0), (r * 1.45, r * .75), r * .8)
        surface.blit(shape, (x - r, y - r))
    elif picture == 'heart':
        for side in (-1, 1):
            pygame.draw.circle(surface, color, (x + side * r * .45, y - r * .3), r * .52)
        pygame.draw.polygon(surface, color, [(x - r * .9, y - r * .05), (x, y + r),
                                             (x + r * .9, y - r * .05), (x, y - r * .4)])
    elif picture == 'leaf':
        curve = [(x + r * .62 * math.sin(math.pi * i / 12), y - r + r * i / 6)
                 for i in range(13)]
        pygame.draw.polygon(surface, color,
                            curve + [(2 * x - px, py) for px, py in reversed(curve)])
        pygame.draw.line(surface, INK, (x, y - r * .5), (x, y + r), 3)
    elif picture == 'fish':
        pygame.draw.ellipse(surface, color, (x - r, y - r * .55, r * 1.5, r * 1.1))
        pygame.draw.polygon(surface, color, [(x + r * .3, y), (x + r, y - r * .6),
                                             (x + r, y + r * .6)])
        pygame.draw.circle(surface, INK, (x - r * .55, y - r * .12), 4)
    else:
        pygame.draw.circle(surface, color, center, r * .55)
        for i in range(8):
            pygame.draw.line(surface, color, ray(i, 8, r * .7), ray(i, 8, r), 5)


class ProfilePicker:
    """Cards for each child, plus a short form to add one."""

    def __init__(self, profiles):
        self.profiles = profiles
        self.font_title = pygame.font.SysFont('arial', 40, bold=True)
        self.font = pygame.font.SysFont('arial', 22, bold=True)
        self.font_small = pygame.font.SysFont('arial', 18)
        self.chosen = None
        self.name = ''
        self.notice = ''
        self.show_players()

    def show_players(self):
        players = self.profiles.list()
        self.adding = not players
        self.cards = self.profiles.free_pictures() if self.adding else players
        if not self.adding and self.profiles.free_pictures():
            self.cards = [*players, None]  # None is the New player card
        self.focus = 0

    def rects(self):
        top = 200 if self.adding else 170
        rows = (len(self.cards) + 2) // 3 if len(self.cards) > 4 else 1
        per_row = 3 if rows > 1 else max(1, len(self.cards))
        result = []
        for i in range(len(self.cards)):
            in_row = min(per_row, len(self.cards) - i // per_row * per_row)
            left = SCREEN_WIDTH // 2 - (in_row * 180 - 20) // 2
            result.append(pygame.Rect(left + i % per_row * 180,
                                      top + i // per_row * 180, 160, 160))
        return result

    def choose(self, index):
        card = self.cards[index]
        if card is None:
            self.adding, self.name = True, ''
            self.cards, self.focus = self.profiles.free_pictures(), 0
        elif self.adding:
            try:
                self.chosen = self.profiles.create(card, self.name)
            except OSError as e:
                print(f'Could not create a profile: {e}')
                self.notice = 'Could not save a new player. Ask a grown-up to check the disk.'
        else:
            self.chosen = card

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects()):
                if rect.collidepoint(event.pos):
                    self.choose(i)
                    break
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                step = 1 if event.key == pygame.K_RIGHT else -1
                self.focus = (self.focus + step) % len(self.cards)
            elif event.key == pygame.K_RETURN:
                self.choose(self.focus)
            elif self.adding and event.key == pygame.K_ESCAPE:
                self.show_players()
            elif self.adding and event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif self.adding and event.unicode.isprintable():
                self.name = (self.name + event.unicode)[:NAME_LIMIT]

    def _text(self, surface, font, text, color, center):
        image = font.render(text, True, color)
        surface.blit(image, image.get_rect(center=center))

    def draw(self, surface):
        surface.fill(INK)
        mid = SCREEN_WIDTH // 2
        self._text(surface, self.font_title,
                   'Pick your picture' if self.adding else 'Who is playing?', CREAM, (mid, 80))
        if self.adding:
            self._text(surface, self.font, f'Name: {self.name}_', GOLD, (mid, 140))
            self._text(surface, self.font_small, 'Type a name if you like, then pick a picture',
                       CREAM, (mid, 172))
        for i, (card, rect) in enumerate(zip(self.cards, self.rects())):
            pygame.draw.rect(surface, CARD, rect, border_radius=14)
            if i == self.focus:
                pygame.draw.rect(surface, GOLD, rect, 4, border_radius=14)
            if card is None:
                self._text(surface, self.font_title, '+', CREAM, (rect.centerx, rect.y + 65))
                label = 'New player'
            else:
                draw_picture(surface, card if self.adding else card.picture,
                             (rect.centerx, rect.y + (80 if self.adding else 65)), 42)
                label = '' if self.adding else card.name
            self._text(surface, self.font, label, CREAM, (rect.centerx, rect.y + 134))
        self._text(surface, self.font_small,
                   self.notice or 'Click a card, or use the arrows and Enter',
                   GOLD if self.notice else (170, 176, 190), (mid, SCREEN_HEIGHT - 30))


def choose_profile(profiles):
    """Run the picker. Returns a Profile, or None if the window was closed."""
    pygame.init()
    pygame.display.set_caption('MathMine')
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    try:
        profiles.import_old_saves()
    except OSError as e:
        print(f'Could not import the earlier save: {e}')
    picker = ProfilePicker(profiles)
    while not picker.chosen:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            picker.handle_event(event)
            if picker.chosen:
                break
        picker.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
    return picker.chosen
