"""Layered scenery, sprite animation and construction effects."""
import math
from functools import lru_cache
from math import sin, pi
import pygame as pg
from pygame.draw import rect, line, circle, polygon
from .scene import ASSETS, TIMES, STEP, feet

INK = '#15152e'
NAVY = '#272039'
IVORY = '#fff0cc'
GOLD = '#ffca54'
CYAN = '#83f9e4'
BROWN = '#703626'
LIGHT = '#ffe49b'


def box(s, c, r, radius=0, w=0):
    rect(s, c, r, w, border_radius=radius)


def panel(s, r, fill=NAVY, trim='#e49839'):
    r = pg.Rect(r)
    box(s, INK, r.move(0, 3), 12)
    box(s, INK, r, 12)
    box(s, trim, r.inflate(-4, -4), 10)
    box(s, fill, r.inflate(-8, -8), 8)
    line(s, LIGHT, (r.x+11, r.y+2), (r.right-11, r.y+2), 2)


@lru_cache(24)
def font(size):
    return pg.font.SysFont('trebuchetms,verdana,arial', size, bold=True)


@lru_cache(240)
def glyph(string, size, color):
    return font(size).render(string, True, color)


def text(s, string, x, y, size=19, color=IVORY, shadow=False):
    image = glyph(str(string), size, color)
    area = image.get_rect(center=(round(x), round(y)))
    if shadow:
        s.blit(glyph(str(string), size, INK), area.move(0, 2))
    s.blit(image, area)


def stone(s, x, y, value, size=48, edge=INK):
    x, y = round(x), round(y)
    a = size // 2
    r = pg.Rect(x-a, y-a, size, size)
    box(s, edge, r, 10)
    box(s, '#ad7150', r.inflate(-4, -4), 8)
    face = r.inflate(-6, -10).move(0, -2)
    box(s, '#f8d19b', face, 7)
    box(s, IVORY, face.inflate(-4, -3), 6)
    line(s, 'white', (x-a+9, y-a+4), (x+3, y-a+4), 2)
    for i, j in ((-a+3, 3), (a-5, -6), (4, a-8)):
        box(s, '#ddad75', (x+i, y+j, 3, 3))
    text(s, value, x, y-3, int(size*.65), INK)


def glow(radius):
    s = pg.Surface((2*radius, 2*radius), pg.SRCALPHA)
    for r in range(radius, 0, -1):
        circle(s, (255, 182, 40, int(155*(1-r/radius)**2)), (radius, radius), r)
    return s


def star(s, x, y, r):
    x, y, r = int(x), int(y), int(r)
    polygon(s, GOLD, [(x-r,y), (x-1,y-1), (x,y-r-2), (x+1,y-1),
                      (x+r,y), (x+1,y+1), (x,y+r+2), (x-1,y+1)])
    box(s, '#fffde1', (x-1, y-1, 3, 3))


def atlas(name, rows, scale):
    sheet = pg.image.load(ASSETS / (name + '.png')).convert_alpha()
    frames = []
    for i in range(4*rows):
        w, h = sheet.get_width()//4, sheet.get_height()//rows
        tile = sheet.subsurface((i%4*w, i//4*h, w, h))
        bounds = tile.get_bounding_rect(min_alpha=80)
        sprite = tile.subsurface(bounds)
        size = round(bounds.width*scale), round(bounds.height*scale)
        frame = pg.transform.smoothscale(sprite, size)
        frames.append((frame, pg.transform.flip(frame, True, False)))
    return frames


def timber(s, x, y, width, height, shade=0):
    outer, inner, shine = (('#ae5229', '#e99543', '#ffcd70'),
                           ('#a4562c', '#f5ae51', '#ffdb83'),
                           ('#216157', '#44ad8b', '#98edb7'))[shade]
    box(s, '#4e2630', (x,y,width,height), 3)
    box(s, outer, (x+1,y+1,width-2,height-2), 2)
    box(s, inner, (x+3,y+2,width-6,height-6), 2)
    line(s, shine, (x+4,y+2), (x+width-5,y+2), 2)
    for i in range(3):
        a = y+5+(x*11+i*17) % (height-10)
        line(s, shine if i == 1 else outer, (x+4+i*3,a), (x+min(width-4,8+i*3), a))


def deck(s, x, y, grouped=None):
    box(s, INK, (x, y+5, 64, 68), 3)
    box(s, '#803c29', (x+2, y+57, 60, 13), 2)
    for i in range(4):
        timber(s, x+i*16, y, 16, 64, i%2)
        for dy in (7, 55):
            circle(s, BROWN, (x+i*16+8, y+dy), 2)
            circle(s, LIGHT, (x+i*16+8, y+dy-1), 1)
    if grouped is not None:
        box(s, '#216157' if grouped else '#92432c', (x+4, y+59, 56, 4), 1)
        box(s, CYAN if grouped else GOLD, (x+5, y+59, 54, 2))


def abutment(s, x, y):
    """Stone bank ends. Only the three spans between them are timber to count."""
    box(s, INK, (x, y+5, 64, 68), 3)
    box(s, '#4b4a63', (x+2, y+2, 60, 68), 2)
    for row in range(4):
        for a,b in ((2,30),(34,28)) if row%2 else ((2,18),(22,24),(48,14)):
            box(s, '#8d8aa3', (x+a, y+2+row*16, b, 14), 3)
            line(s, '#b9b5c9', (x+a+3,y+3+row*16), (x+a+b-4,y+3+row*16))


def cord(s, x, y, mint=False, sag=7):
    points = [(x+i, y+round(sag*sin(i*pi/64))) for i in range(0,65,4)]
    for delta, col, w in ((2, INK, 7),(0,BROWN,6),(0,'#67d4ac' if mint else '#f9b846',4),(-1,LIGHT,1)):
        pg.draw.lines(s, col, False, [(a,b+delta) for a,b in points], w)
    for a,b in points[1::2]:
        line(s, '#418878' if mint else '#b66932', (a-1,b+2), (a+1,b-1))


def post(s, x, y):
    timber(s, x-9, y-38, 18, 44)
    for dy in (-29, -7):
        box(s, INK, (x-10,y+dy,20,6), 2)
        box(s, '#64617a', (x-8,y+dy+1,16,2))
        circle(s, GOLD, (x,y+dy+3), 2)
    box(s, INK, (x-12,y-45,24,16), 4)
    box(s, '#dd8025', (x-10,y-43,20,12), 3)
    box(s, GOLD, (x-10,y-43,20,8), 3)
    line(s, IVORY, (x-7,y-42), (x+4,y-42), 2)


class Painter:
    def __init__(self):
        self.banks = pg.transform.smoothscale(pg.image.load(ASSETS/'banks.png').convert(), (800,600))
        self.hero = atlas('explorer', 4, .355)
        self.friend = atlas('friend', 2, .19)
        self.halos = [glow(r) for r in (24,32,40,48)]
        self.shadow = pg.Surface((56,14),pg.SRCALPHA)
        pg.draw.ellipse(self.shadow, (32,19,42,104), self.shadow.get_rect())

    def landscape(self, s, t):
        s.blit(self.banks, (0,0))
        # Moving glints follow the stream, avoiding the ghosted work area.
        for i in range(36):
            y = int((i*41 + t*.017) % 600)
            if 278 < y < 400 or 422 < y < 489:
                continue
            x = int(491 + (i*67)%104 + 40*math.cos(y/136) + 5*sin(t/790+i))
            w = round(6+5*sin(i+t/360))
            if y > 390:
                x = 515 + (i*67)%90
            if w > 4:
                box(s, '#7befe3' if i%3 else LIGHT, (x,y,w,2))
            if w == 11 and i%4 == 0:
                star(s, x+4, y, 4)
        for x,y in ((168,184),(103,176)):
            light = self.halos[2+int(sin(t/320)>0)]
            s.blit(light,light.get_rect(center=(x,y)))
        # The sign swings around the bracket. Its button face stays readable.
        x = 296 + round(2*sin(t/500))
        box(s, INK, (247,110,69,10), 3)
        box(s, '#a45c31',(248,112,66,5), 2)
        for dx in (-12,12):
            line(s, INK, (296+dx,117), (x+dx,139), 4)
            line(s, GOLD, (296+dx,117), (x+dx,139))
        panel(s, (x-23,133,46,44))
        box(s, GOLD, (x-12,152,24,6), 2)
        box(s, GOLD, (x-3,143,6,24), 2)

    def bridge(self, s, g, t):
        stage = g.shown
        elapsed = g.now - g.changed
        times = TIMES[stage] if g.mode == 'build' else ()
        n = sum(elapsed >= a for a in times)
        boards_lost = g.damage if stage == 1 else 0
        ropes_lost = g.damage if stage == 2 else 0
        for x in (384,640):
            abutment(s, x, 320)
        for i in range(3):
            x = 448+i*64
            if (stage and i < 3-boards_lost) or i < n:
                deck(s,x,320,i < g.splits[0])
            else:
                outline = GOLD if boards_lost else IVORY
                for a in range(0, 64, 12):
                    for y in (329,374):
                        box(s, outline, (x+a,y,8,3))
                for b in range(329,375,12):
                    box(s, outline,(x,b,3,8))
                    box(s, outline,(x+61,b,3,8))
        if stage < 2:
            for x in (390, 698):
                for y in (319, 374):
                    timber(s, x-8, y-10, 16, 22)
                    box(s, INK, (x-10,y-11,20,12),3)
                    box(s,'#d58543',(x-8,y-9,16,8),2)
                    line(s, LIGHT,(x-6,y-8),(x+4,y-8),2)
        if stage >= 1:
            for i in range(5):
                x = 384+i*64
                if (stage >= 2 and i < 5-ropes_lost) or i < n:
                    cord(s,x,301,i < g.splits[1])
                else:
                    for a in range(0,64,10):
                        box(s,GOLD if ropes_lost else IVORY,(x+a,301,6,3))
                if stage < 3:
                    line(s, BROWN, (x+1,303),(x+1,321),3)
                circle(s, INK, (x+1,302),4)
                circle(s, LIGHT, (x+1,301),2)
            if stage < 3:
                line(s, INK, (438,309),(438,381),6)
                for y in range(310,380,10):
                    box(s,'#f37344',(435,y,6,6))
        if stage >= 2:
            post(s,392,320)
            if stage == 3 or n >= 1:
                post(s,696,320)
            else:
                for y in (320,384):
                    box(s,IVORY,(686,y-42,20,46),4,2)
        if stage == 3:
            line(s, INK, (696,278), (696,214), 7)
            line(s, '#c17b38', (696,278), (696,214), 3)
            circle(s, INK, (696,211), 7)
            circle(s, GOLD, (696,210), 5)
            d = round(4*sin(t/270))
            points = [(697,220),(721,218+d),(758,235+d),(720,250+d),(697,253)]
            polygon(s, '#ec5141' if not g.flag else '#298679', points)
            pg.draw.lines(s, INK, True, points, 2)
            polygon(s,IVORY,[(710,242+d),(710,234+d),(715,229+d),
                              (726,228+d),(724,236+d),(717,242+d)])
            line(s, BROWN,(708,244+d),(722,232+d),2)
        # Only the newly lost unit moves. The matching empty socket stays visible.
        fall = (g.now-g.last_loss)/600
        if g.damage and not g.reduced and 0 <= fall < 1:
            loose = pg.Surface((76,80), pg.SRCALPHA)
            if boards_lost:
                i = 3-boards_lost
                deck(loose,6,4,i < g.splits[0])
                x,y = 480+64*i,352
            else:
                i = 5-ropes_lost
                cord(loose,6,36,i < g.splits[1],round(7+16*fall))
                x,y = 416+64*i,305
            loose = pg.transform.rotate(loose,-32*fall)
            loose.set_alpha(int(255*(1-fall**3)))
            s.blit(loose,loose.get_rect(center=(x-12*fall,y-12*sin(pi*fall)+100*fall**2)))
        if times and not g.reduced:
            for i, at in enumerate(times):
                if 80 < elapsed < at:
                    p = (elapsed-80)/(at-80)
                    tx = (480+64*i,416+64*i,696)[stage]
                    ty = (352,301,293+i*64)[stage]
                    x = round((280+i*38)*(1-p)+tx*p)
                    y = round(535*(1-p)+ty*p-72*sin(pi*p))
                    if stage == 2:
                        post(s,x,y)
                    else:
                        timber(s,x-17,y-10,34,20,2 if i < g.splits[-1] else 1)

    def actors(self,s,g,t):
        x,y = g.pos
        moving = bool(g.travel)
        progress = g.travel/STEP
        bounce = 0 if g.reduced else round(3*sin(pi*progress))
        flip = g.facing == 3
        row = (0,1,2,0)[g.facing]
        frame = row*4
        if moving and not g.reduced:
            frame += (1,2,3,0)[(g.steps%2)*2+int(progress>=.5)] if not row else (1,0,2,0)[(g.steps%2)*2+int(progress>=.5)]
        elif not g.reduced:
            bounce += round(sin(t/430))
        if not g.reduced and g.now-g.pickup < 180:
            frame = 12 if g.now-g.pickup < 90 else 13
        if g.mode == 'build':
            frame = 13
        if g.now-g.cheer < 560 and not g.reduced:
            frame = 14
            bounce = round(20*sin(pi*(g.now-g.cheer)/560))
        sprite = self.hero[frame][flip]
        s.blit(self.shadow,(x-28,y-8))
        s.blit(sprite, sprite.get_rect(midbottom=(x,y-bounce)))
        bx,by = map(round,g.bug)
        rising = g.now - g.landed
        fly = g.follow or g.shown >= 2
        pose = (0 if t%4100 < 800 and not g.bag else 1) if not g.shown else 2
        if fly:
            pose = 4 + int(t//82)%4
            by -= 17 + round(4*sin(t/250))
        elif 0 <= rising < 500 and g.stage == 1 and not g.reduced:
            by -= round(13*sin(pi*rising/500))
        facing = bx < x
        image = self.friend[pose][facing]
        if not g.follow:
            s.blit(self.shadow, (bx-28,363))
        s.blit(image,image.get_rect(midbottom=(bx,by)))
        light = self.halos[1+int(sin(t/340)>.2)]
        s.blit(light, light.get_rect(center=(bx+(-15 if facing else 15),by-13)))
        if g.follow and moving and not g.reduced:
            for i in range(3):
                star(s,bx+(-1 if facing else 1)*(28+i*13),by-8+6*sin(i+t/150),5-i)

    def draw(self,s,g):
        if g.mode == 'kingdom' or (g.mode in ('pause','confirm') and g.previous == 'kingdom'):
            if not hasattr(self,'court'):
                from .court_art import CourtyardArt
                self.court = CourtyardArt()
            self.court.draw(s,g,self)
            return
        if g.place in g.sites:
            from . import boardwalk_art, caverns_art, ferry_art, homes_art, mill_art
            dict(mill=mill_art, boardwalk=boardwalk_art, homes=homes_art, ferry=ferry_art,
                 caverns=caverns_art)[g.place].draw(s,g,self)
            return
        t = 0 if g.reduced else g.now
        self.landscape(s,t)
        self.bridge(s,g,t)
        for (a,b),v in g.ground.items():
            x,y = feet((a,b))
            s.blit(self.shadow,(x-28,y-8))
            stone(s,x,y-26-(0 if g.reduced else round(2*sin(t/340+a))),v)
        self.actors(s,g,t)
        if g.shown >= 2:
            post(s,392,384)
            if g.shown == 3 or (g.mode == 'build' and g.now-g.changed >= 400):
                post(s,696,384)
        if g.shown == 3:
            for i in range(5):
                cord(s,384+i*64,380,False,3)
        if g.reduced:
            return
        if g.stage < 2 and g.bag and g.mode == 'field' and g.now-g.pickup < 350:
            p = (g.now-g.pickup)/350
            x,y = feet(g.cell if not g.travel else g.origin)
            x = x*(1-p)+(693-49*(len(g.bag)-1))*p
            y = (y-35)*(1-p)+41*p-52*sin(pi*p)
            stone(s,x,y,g.bag[-1],34)
        for kind, start, x, y in g.effects:
            p = (g.now-start)/(850 if kind == 'win' else 440)
            if p >= 1:
                continue
            for i in range(12 if kind == 'win' else 6):
                a = i*2.4
                dx = x+int((18+p*(65 if kind=='win' else 23))*sin(a))
                dy = y-26+int(20*math.cos(a)-60*p+30*p*p)
                if kind == 'puff':
                    circle(s, LIGHT,(dx,dy+22),round(5*(1-p)))
                else:
                    star(s,dx,dy,6*(1-p))
        for i in range(3):
            a = (t/9600+i/3)%1
            bx = round(65+i*286+34*sin(a*14+i))
            by = round(600*a)
            if by < 260 or by > 450:
                polygon(s, '#ff9984', [(bx,by),(bx+4,by-4),(bx+10,by-5),(bx+6,by)])

