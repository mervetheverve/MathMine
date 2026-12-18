"""Simple shapes and interface shared by the World 1 building sites."""
from math import sin
import pygame as pg
from pygame.draw import circle, line, polygon
from .art import GOLD, INK, IVORY, NAVY, box, font, panel, text
from .piles import BUSY, chip_rect
from .site import ACTION, RETURN, SITE_PAUSE

WATER, FOAM = '#3fb3c9', '#b9f5ee'
ALERT = (150, 8, 580, 58)
# Parts already there, then two colors that take turns. None of them is the blinking gold.
COLORS = {None: '#b86f3d', 1: '#44ad8b', 2: '#a08be0'}
SHADES = (1, 2)  # two timber colors, so each pile stays visible after joining


def sky(s):
    s.fill('#29406b')
    polygon(s, '#3a4f7d', [(0, 190), (130, 70), (260, 170), (420, 60), (560, 165), (700, 40),
                           (800, 130), (800, 300), (0, 300)])
    for x in (684, 700, 716):  # the cold castle windows
        box(s, '#1b2140', (x-4, 82, 8, 14), 3)
    for i in range(14):
        circle(s, '#1f5a50', (i*63-10, 252+(i*37) % 22), 50)


def river(s, t):
    box(s, '#8a6a3c', (0, 432, 800, 10))
    box(s, '#2b7f9e', (0, 442, 800, 158))
    for i in range(26):
        box(s, WATER, ((i*97+t*.05) % 840-20, 452+(i*23) % 86, 22, 2))


def actors(s, g, m, painter, t, busy):
    """The hero and the beetle. m is the site they are in."""
    x, y = map(round, m.pos)
    moving = m.walking and not g.reduced
    row = (0, 1, 2, 0)[m.facing]
    frame = row*4
    if moving:
        frame += ((1, 2, 3, 0) if not row else (1, 0, 2, 0))[int(t//76) % 4]
    elif busy:
        frame = 13
    lift = round(3*abs(sin(t/97))) if moving else round(sin(t/430))
    s.blit(painter.shadow, (x-28, y-7))
    image = painter.hero[frame][m.facing == 3]
    s.blit(image, image.get_rect(midbottom=(x, y-lift)))
    bx, by = map(round, m.beetle)
    by += round(4*sin(t/270))
    pulse = m.hinting and (g.reduced or int((m.now-m.idle_since)/400) % 2)
    glow = painter.halos[3 if pulse else 1]
    s.blit(glow, glow.get_rect(center=(bx-12, by+6)))
    if pulse:
        circle(s, GOLD, (bx, by), 34, 3)
    sprite = painter.friend[4+int(t//82) % 4][1]
    s.blit(sprite, sprite.get_rect(center=(bx, by)))


def blink(m, t):
    """True while the place that needs something is lit. t is 0 with reduced motion."""
    return m.phase == 'roam' and (not t or int(t/400) % 2 == 1)


def spotlight(s, r, lit):
    """Blink around a place to work."""
    if lit:
        box(s, INK, r.inflate(12, 12), 10, 7)
        box(s, GOLD, r.inflate(9, 9), 9, 4)


def chip(s, r, n):
    """A chosen number. Clicking it takes it back.

    The badge on the corner points up at the piles. A cross beside the number read as "2 times".
    """
    box(s, GOLD, r, 6)
    box(s, '#484565', r.inflate(-4, -4), 5)
    text(s, n, r.centerx, r.centery-1, min(21, r.h-3), GOLD)
    x, y = r.right-1, r.y+1
    k = 9 if r.h > 24 else 7
    circle(s, INK, (x, y), k)
    circle(s, '#b8402f', (x, y), k-2)
    polygon(s, IVORY, [(x-k//2, y), (x, y-k//2), (x+k//2, y)])
    box(s, IVORY, (x-1, y, 3, k//2))


def cross(s, x, y, size=9):
    """Marks a part that does not belong."""
    for color, width in ((INK, 8), ('#fa7358', 4)):
        for d in (-size, size):
            line(s, color, (x-size, y-d), (x+size, y+d), width)


def arrow(s, x, y, t, down=True):
    """A bouncing arrow with its tip at x, y."""
    bounce = round(4*sin(t/160))
    for grow, color in ((4, INK), (0, GOLD)):
        w, h = 11+grow, 16+grow
        if down:
            points = [(x-w, y-h+bounce), (x+w, y-h+bounce), (x, y+grow+bounce)]
        else:
            points = [(x+h+bounce, y-w), (x+h+bounce, y+w), (x-grow+bounce, y)]
        polygon(s, color, points)


def guide(s, t, rects, words, at, down=True):
    """Outline everything that can be clicked next and say so beside it.

    All the choices light up alike, so this never gives away the answer.
    at is the left edge and center height of the label.
    """
    glow = GOLD if not t or int(t/400) % 2 else IVORY
    for r in rects:
        box(s, glow, r.inflate(8, 8), 8, 3)
    x, y = at
    w = font(18).size(words)[0]+28
    panel(s, (x, y-17, w, 34), '#b3402f')
    text(s, words, x+w//2, y-1, 18)
    if down:
        arrow(s, x+w//2, y+30, t)
    else:
        arrow(s, x-24, y, t, False)


def rack(s, m, icon):
    """The piles on offer. icon(s, x, y, i) draws one part in a 14 x 20 space."""
    if not m.choosing:
        return
    for i, n in enumerate(m.job.rack):
        r = m.rack_rect(i)
        used = i in m.placed
        if used:
            box(s, '#4f8038', r, 6)
            box(s, IVORY, r, 6, 2)
        else:
            box(s, INK, r.move(0, 3), 6)
            box(s, NAVY, r, 6)
            cols = -(-n//m.rows)
            for j in range(n):
                x = round(r.x+5+j % cols*m.unit)
                if m.unit == 15 and m.rows == 1:
                    icon(s, x, r.y+21, j)
                else:
                    small = pg.Surface((14, 20), pg.SRCALPHA)
                    icon(small, 0, 0, j)
                    tall = 20 if m.rows == 1 else 11
                    s.blit(pg.transform.scale(small, (max(7, round(m.unit)-1), tall)),
                           (x, r.y+21+j//cols*12 - (2 if m.rows > 1 else 0)))
        text(s, n, r.centerx, r.y+11, 17, IVORY if used else GOLD)


def laid(m):
    """Color of each filled place. None marks one that was there from the start."""
    return [None]*m.job.start+[SHADES[g % 2] for g, n in enumerate(m.groups) for _ in range(n)]


def extra(m, i):
    """True if part i was one too many in the last try."""
    return m.tested and i >= m.job.need


def pile_pointers(m):
    """What to click next and the words beside it. Empty while the child is adding."""
    if m.phase != 'roam' or not m.job or m.placed and not m.tested and not m.nudged:
        return [], ''
    over = m.tested and m.total > m.job.need
    rects = [m.rack_rect(i) for i in range(len(m.job.rack)) if (i in m.placed) == over]
    if over:
        return rects, 'Click one to take it back'
    if m.tested:
        # Point only at piles that can still lead to the answer (engine review P0).
        helpful = m.helpful()
        if helpful:
            return [m.rack_rect(i) for i in helpful], 'Add one of these'
        return [m.rack_rect(i) for i in m.placed], 'Swap one of these'
    return rects, f'Click the {m.job.parts()}'


def pile_alert(m):
    """Why the last try did not work."""
    if not m.choosing or not m.tested:
        return ''
    gap = m.total-m.job.need
    parts = m.job.parts(abs(gap))
    return f'{gap} {parts} too many!' if gap > 0 else f'{-gap} more {parts} needed!'


def pile_sum(s, m, goal):
    """The sum so far, in the bottom bar, from the very start. False if there is no problem.

    Gabe could not tell what to add when the bar showed only words.
    """
    if not m.choosing:
        return False
    if m.tested:
        goal = 'Click a number to take it back.' if m.total > m.job.need else 'Add or swap a pile.'
    elif m.placed:
        goal = f'Make {m.job.need}, then press the button.'
    chosen = len(m.groups)
    if chosen < BUSY:
        text(s, goal, 152, 566, 15)
    if m.job.start:
        text(s, f'{m.job.start} +', chip_rect(0, 1, chosen).x-24, 565, 20, GOLD)
    x = chip_rect(0, m.job.start).x
    for i, n in enumerate(m.groups):
        r = chip_rect(i, m.job.start, chosen)
        if i:
            text(s, '+', r.x-6, 565, 20, GOLD)
        chip(s, r, n)
        x = r.right
    # The total appears only after a test, so adding stays the child's job.
    if not m.placed:
        words = f'?  +  ?  =  {m.job.need}'
        text(s, words, x+font(20).size(words)[0]//2+(12 if m.job.start else 0), 565, 20, GOLD)
    elif m.tested:
        text(s, f'= {m.total}', x+23, 565, 20, GOLD)
    return True


def frame(s, g, m, button, back, title, action, ready, alert='', only=False):
    """Title, buttons and the empty message strip.

    An alert takes the title's place and says why the last try did not work.
    only means the button is the one thing to do, so an arrow points at it.
    """
    button(s, RETURN, back)
    if alert:
        panel(s, ALERT, '#b3402f')
        text(s, alert, ALERT[0]+ALERT[2]//2, 36, 23, IVORY, True)
    else:
        panel(s, (222, 12, 356, 46))
        text(s, title, 400, 34, 21, GOLD)
    panel(s, SITE_PAUSE)
    for x in (-10, 4):
        box(s, IVORY, (SITE_PAUSE.centerx+x, 24, 6, 19), 1)
    panel(s, (8, 538, 784, 58))
    if m.phase == 'roam':
        button(s, ACTION, action, False, ready, not ready)
        if only:
            arrow(s, ACTION.centerx, ACTION.y-14, 0 if g.reduced else m.now)
