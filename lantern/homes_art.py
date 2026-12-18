"""Simple shapes for the two homes. Sprites replace these one beat at a time.

Positions and timing come from homes.py. Nothing here changes the game.
"""
from math import cos, pi, sin
import pygame as pg
from pygame.draw import circle, ellipse, line, polygon
from .art import CYAN, GOLD, INK, IVORY, LIGHT, NAVY, box, panel, text, timber, star
from .homes import (ACTIONS, CENTERS, CHIP, DECK, FAMILY, FLOOR, FULL, HALF, HOME, PIP, ROOF, ROPE,
                    SUPPORTS, TIMES, WAITING, rung_rect, shingle_rect, support_rect)
from .site_art import (COLORS, actors, blink, chip, cross, extra, frame, guide, laid, pile_alert,
                       pile_pointers, pile_sum, rack, river, sky, spotlight)

NAMES = ("Pip's house", 'The treehouse')
CORAL, MINT = '#fa7358', '#67d4ac'
FLAGS = (CORAL, MINT)


def backdrop(s, t):
    sky(s)
    box(s, '#5f9a3f', (0, 330, 800, 80))
    river(s, t)
    box(s, INK, (0, 396, 800, 136))
    for i in range(27):
        timber(s, i*30-2, 400, 30, 128, i % 2)
    box(s, INK, (0, 436, 800, 96))
    box(s, '#5a3527', (0, 440, 800, 88))


def emblem(s, x, y, h):
    circle(s, INK, (x, y), 17)
    circle(s, NAVY, (x, y), 15)
    if h == PIP:
        box(s, '#c9c6da', (x-9, y-3, 18, 11), 4)
        line(s, '#c9c6da', (x-12, y-3), (x+11, y-3), 3)
        line(s, GOLD, (x+3, y-5), (x+9, y-12), 3)
    else:
        for r in (11, 6):
            circle(s, '#f9b846', (x, y), r, 3)


def flag(s, x, y, color, t):
    d = round(2*sin(t/270))
    line(s, INK, (x, y), (x, y-40), 5)
    polygon(s, INK, [(x, y-42), (x+29, y-32+d), (x, y-20)])
    polygon(s, color, [(x+2, y-38), (x+24, y-32+d), (x+2, y-24)])


def part(s, m, r, shade, over):
    """One shingle or rung."""
    box(s, INK, r, 3)
    box(s, COLORS[shade], r.inflate(-4, -4), 2)
    if over:
        cross(s, *r.center, 5)


def places(s, m, h, rect, need, filled, lit, shake):
    """Filled places, then the empty ones, which blink."""
    for i in range(max(need, len(filled))):
        r = rect(h, i, need)
        if i < len(filled):
            part(s, m, r.move(shake, 0), filled[i], m.target == h and extra(m, i))
        else:
            box(s, GOLD if lit else NAVY, r, 3)
            box(s, IVORY, r, 3, 2)


def ladder(s, m, h, lit, shake):
    cx = CENTERS[h]
    box(s, INK, (cx-25, FLOOR+12, 50, 98), 3)
    for x in (cx-24, cx+19):
        box(s, '#a86a3a', (x, FLOOR+12, 5, 98), 2)
    if m.stages[h] < FAMILY:
        return
    job = m.ladder(h)
    mended = m.laid[h] or m.stages[h] == HOME
    mine = m.target == h and not mended
    filled = [None]*job.need if mended else laid(m) if mine else [None]*job.start
    places(s, m, h, rung_rect, job.need, filled, lit and mine, shake if mine else 0)


def house(s, m, h, t):
    cx, half, stage = CENTERS[h], HALF[h], m.stages[h]
    mine = m.target == h
    phase = m.phase if mine else 'roam'
    p = min(1, m.age/TIMES[m.phase]) if phase != 'roam' else 1
    standing = m.standing[h]
    full = FULL[h] if stage > SUPPORTS else standing
    shake = round(3*sin(m.age/60)) if phase == 'slip' else 0
    trying = m.carry if phase == 'lean' else 0
    lean = 5*sin(m.age/80) if phase == 'lean' else 0
    lit_up = mine and blink(m, t)  # the place that needs something
    # Supports. Every missing one is a countable gap.
    for i in range(FULL[h]):
        x = round(cx-half+14+i*(2*half-28)/(FULL[h]-1))
        new = phase == 'prop' and i >= standing
        rise = round(40*(1-p)) if new else 0
        if i < full or i < standing+trying:
            timber(s, x-7, FLOOR+10+rise, 14, 104-rise, 2 if i >= standing else i % 2)
        else:
            flash = phase == 'lean' and int(m.age/180) % 2
            box(s, GOLD if lit_up else NAVY, (x-8, FLOOR+13, 16, 100), 3)
            box(s, GOLD if flash else IVORY, (x-8, FLOOR+13, 16, 100), 3, 2)
    spare = standing+trying-FULL[h]
    for i in range(max(0, spare)):  # supports with nowhere to go
        box(s, INK, (cx+half+8+i*16, 340, 14, 56), 3)
        box(s, GOLD, (cx+half+10+i*16, 342, 10, 52), 2)
    # Floor and walls.
    tilt = lean if m.carry < m.missing else 0
    floor = [(cx-half-8, FLOOR-tilt), (cx+half+8, FLOOR+tilt),
             (cx+half+8, FLOOR+12+tilt), (cx-half-8, FLOOR+12-tilt)]
    polygon(s, INK, [(x+dx, y+dy) for (x, y), dx, dy in zip(floor, (-3, 3, 3, -3), (-3, -3, 3, 3))])
    polygon(s, '#e99543', floor)
    walls = pg.Rect(cx-half+6, 196, 2*half-12, FLOOR-198)
    if stage == SUPPORTS:
        for x in range(walls.x, walls.right, 14):
            box(s, IVORY, (x, walls.y, 8, 3))
        for y in range(walls.y, walls.bottom, 14):
            box(s, IVORY, (walls.x, y, 3, 8))
            box(s, IVORY, (walls.right-3, y, 3, 8))
        emblem(s, cx, 236, h)
    else:
        box(s, INK, walls.inflate(6, 4), 4)
        box(s, ('#a4562c', '#8c6a3c')[h], walls, 2)
        for x in range(walls.x+16, walls.right, 16):
            line(s, '#7a4326', (x, walls.y+2), (x, walls.bottom-3))
        lit = stage == HOME and (phase != 'home' or p > .75)
        box(s, INK, (cx-16, 230, 32, 60), 3)
        box(s, '#3b2a3e' if phase == 'home' and p < .75 else '#216157', (cx-13, 233, 26, 57), 2)
        for dx in (-half//2-4, half//2+4):
            box(s, INK, (cx+dx-15, 226, 30, 30), 3)
            box(s, '#ffd98a' if lit else '#4b3a4e', (cx+dx-12, 229, 24, 24), 2)
            line(s, INK, (cx+dx, 229), (cx+dx, 252), 2)
        ladder(s, m, h, lit_up, shake)
        if lit:
            # The family's workshop opens under the house.
            box(s, INK, (cx+28, 318, half-34, 46), 4)
            box(s, '#ffd98a', (cx+31, 321, half-40, 40), 2)
            emblem(s, cx+half//2+11, 342, h)
    y = 196
    if stage > ROOF:
        polygon(s, INK, [(cx-half-12, y+4), (cx, y-70), (cx+half+12, y+4)])
        polygon(s, '#2f8f7c', [(cx-half-4, y), (cx, y-63), (cx+half+4, y)])
        need = m.roof(h).need
        for i in range(need):
            r = shingle_rect(h, i, need)
            box(s, INK, r, 3)
            box(s, '#44ad8b', r.inflate(-4, -4), 2)
    else:
        for i in range(0, 10 if stage == SUPPORTS else 0, 2):
            a, b = i/10, (i+1)/10
            for side in (-1, 1):
                line(s, IVORY, (cx+side*(half+6)*a, y-68*(1-a)),
                     (cx+side*(half+6)*b, y-68*(1-b)), 2)
        if stage == ROOF:
            places(s, m, h, shingle_rect, m.roof(h).need, laid(m) if mine else [], lit_up, shake)
        # The roof kit waits beside the house.
        x = cx+half+50
        polygon(s, INK, [(x-32, 398), (x, 372), (x+32, 398)])
        polygon(s, '#2f8f7c', [(x-25, 396), (x, 377), (x+25, 396)])
    if stage == FAMILY and not (mine and m.job):
        spotlight(s, pg.Rect(cx-13, 233, 26, 57), lit_up)
    if stage == HOME and (phase != 'home' or p > .75):
        flag(s, cx, 136, FLAGS[h], t)
    if m.phase == 'roam' and m.step < m.last and mine:
        top = 88+round(3*sin(t/300))
        polygon(s, INK, [(cx-15, top-13), (cx+15, top-13), (cx, top+9)])
        polygon(s, GOLD, [(cx-10, top-10), (cx+10, top-10), (cx, top+4)])


def animal(s, x, y, size, fur, shirt, ears):
    """Placeholder villager."""
    ellipse(s, '#6d3c22', (x-size*.5, y-5, size, 9))
    box(s, INK, (x-size*.36, y-size*.95, size*.72, size*.95), 7)
    box(s, shirt, (x-size*.28, y-size*.87, size*.56, size*.8), 6)
    for side in (-1, 1):
        box(s, INK, (x+side*size*.2-4, y-size*1.5-ears, 8, ears+14), 4)
        box(s, fur, (x+side*size*.2-2, y-size*1.5-ears+2, 4, ears+10), 2)
    circle(s, INK, (x, y-size*1.2), size*.42)
    circle(s, fur, (x, y-size*1.2), size*.42-3)
    for side in (-1, 1):
        circle(s, INK, (x+side*size*.15, y-size*1.23), 2)


def family(s, m, h, t):
    stage = m.stages[h]
    moving = m.phase == 'home' and m.target == h
    if stage == HOME and not moving:
        return
    x, y = m.families[h], DECK-4
    if moving:
        p = min(1, m.age/TIMES['home'])
        if p > .75:
            return
        cx = CENTERS[h]
        if p < .4:
            x += (cx-x)*p/.4
        else:  # up the ladder
            x, y = cx, y-(DECK-4-FLOOR)*(p-.4)/.35
    bounce = abs(round(3*sin(t/90))) if moving or m.leading and m.target == h else 0
    y -= bounce
    if h == PIP:
        animal(s, x-15, y, 38, '#b98657', CORAL, 2)
        animal(s, x+13, y, 26, '#c99a68', '#f9b846', 2)
        bundle = x-32, y-20
    else:
        animal(s, x-8, y, 38, '#dedbe8', MINT, 16)
        bundle = x+17, y-16
    circle(s, INK, bundle, 10)
    circle(s, FLAGS[h], bundle, 8)


def supports(s, m):
    if m.phase not in ('roam', 'lean') or m.step == m.last or m.stage != SUPPORTS:
        return
    for i in range(m.stock):
        r = support_rect(i)
        taken = i < m.carry
        if m.phase == 'lean' and taken:
            continue
        if taken:
            r = r.move(0, -8)
            box(s, CYAN, r.inflate(8, 8), 6)
        box(s, INK, r.inflate(2, 2), 4)
        timber(s, r.x+2, r.y+2, r.w-4, r.h-4, 2 if taken else i % 2)
        if taken:
            text(s, i+1, r.centerx, r.centery, 20, IVORY, True)


def icon(m):
    """Draws one shingle or rung in a pile."""
    def one(s, x, y, i):
        if m.stage == ROOF:
            box(s, INK, (x, y+2, 14, 16), 3)
            box(s, '#44ad8b', (x+2, y+4, 10, 12), 2)
        else:
            line(s, INK, (x+3, y+17), (x+10, y+2), 7)
            line(s, '#f5ae51', (x+3, y+17), (x+10, y+2), 3)
    return one


def draw(s, g, painter):
    m = g.homes
    t = 0 if g.reduced else m.now
    backdrop(s, t)
    for h in (PIP, ROPE):
        house(s, m, h, t)
    for h in (PIP, ROPE):
        if m.stages[h] < HOME:
            flag(s, WAITING[h]-30, 330, FLAGS[h], t)
        family(s, m, h, t)
    supports(s, m)
    rack(s, m, icon(m))
    actors(s, g, m, painter, t, m.phase in ('prop', 'roof'))
    if m.phase in ('prop', 'roof', 'home') and not g.reduced:
        p = m.age/TIMES[m.phase]
        for i in range(12):
            star(s, CENTERS[m.target]+120*p*sin(i*2.4), 240+90*p*cos(i*2.4), 6*(1-p))


def status(m):
    name = NAMES[m.target]
    if m.phase == 'home':
        return 'Home again!'
    if m.step == m.last:
        return 'Both families are home! Now they can fix the ferry.'
    if m.stage == SUPPORTS:
        if m.carry:
            return f'{name} needs {FULL[m.target]} in all.'
        return f'{name}: how many are missing?'
    if m.stage == ROOF:
        return f'{name}: the roof needs {m.job.need} shingles.'
    return f'{name} is ready. Fetch the family.'


def alert(m):
    """Why the house did not stand."""
    if m.step < m.last and m.stage != SUPPORTS:
        return pile_alert(m)
    if m.step == m.last or not m.carry_tested:
        return ''
    gap = m.missing-m.carry
    thing = f"{abs(gap)} support{'s' if abs(gap) > 1 else ''}"
    return f'The house leans! {thing} still missing.' if gap > 0 else f'{thing} too many!'


def pointers(m):
    """What to click next and the words beside it. Empty when only the button is left."""
    if m.step < m.last and m.stage != SUPPORTS:
        return pile_pointers(m)
    if m.phase != 'roam' or m.step == m.last or m.carry and not m.carry_tested:
        return [], ''
    long = m.carry > m.missing
    rects = [support_rect(i).move(0, -8 if i < m.carry else 0) for i in range(m.stock)
             if (i < m.carry) == long]
    return rects, 'Put some back' if long else 'Add more' if m.carry else 'Click the supports'


def homes_overlay(s, g, button):
    m = g.homes
    done = m.step == m.last
    sums = not done and m.stage == SUPPORTS and m.phase in ('roam', 'lean')
    if sums:
        ready = m.carry > 0 and not m.carry_tested
    else:
        ready = not m.job or bool(m.placed) and not m.tested
    title, action = 'Bring both families home', 'To the ferry' if done else ACTIONS[m.stage]
    if m.job:
        what = 'roof' if m.stage == ROOF else 'ladder'
        title = f'This {what} needs {m.job.need} {m.job.parts()}'
        action = ('Raise the roof', 'Fix the ladder')[m.stage-ROOF]
    frame(s, g, m, button, 'Ramp', title, action, ready, alert(m), not sums and not m.job)
    if sums:
        text(s, status(m), 182, 566, 15)
        start = m.standing[m.target]
        # Before a test the goal is shown. After a miss, what was really built.
        total = start+m.carry if m.carry_tested else FULL[m.target]
        text(s, f'{start}  +', 392, 565, 22, GOLD)
        if m.carry:
            chip(s, CHIP, m.carry)
        else:
            text(s, '?', CHIP.centerx, 565, 22, GOLD)
        if m.carry_tested or not m.carry:
            text(s, f'=  {total}', 506, 565, 22, GOLD)
    elif done or not m.job or not pile_sum(s, m, f'The roof needs {m.job.need} shingles.' if m.stage == ROOF
                              else f'{m.job.start} {m.job.parts(m.job.start)} in. How many more?'):
        text(s, status(m), 278, 566, 17)
    rects, words = pointers(m)
    if rects:
        at = (588, 484)
        if m.job:  # beside the last pile
            at = m.rack_rect(len(m.job.rack)-1).right+42, 485
        guide(s, 0 if g.reduced else m.now, rects, words, at, False)
