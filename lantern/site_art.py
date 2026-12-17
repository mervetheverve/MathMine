"""Simple shapes and interface shared by the World 1 building sites."""
from math import sin
from pygame.draw import circle, polygon
from .art import GOLD, IVORY, box, panel, text
from .site import ACTION, RETURN, SITE_PAUSE

WATER, FOAM = '#3fb3c9', '#b9f5ee'
ALERT = (150, 8, 580, 58)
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


def frame(s, g, m, button, back, title, action, ready, alert=''):
    """Title, buttons and the empty message strip.

    An alert takes the title's place and says why the last try did not work.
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
