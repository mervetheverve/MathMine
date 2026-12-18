"""Input, interface and application loop for the Lantern Crossing."""
import math
import random
import pygame as pg
from pygame.draw import line, circle
from systems.sounds import SoundManager, _make_wav, _tone, _sweep
from .art import (Painter, box, panel, stone, text, timber, INK, IVORY, NAVY,
                  GOLD, CYAN, BROWN, LIGHT)
from .scene import Scene, ROOT, PARTS, TARGETS, near, feet
from .site import VARIANTS
from .court_art import court_overlay
from .mill_art import mill_overlay
from .boardwalk_art import boardwalk_overlay
from .homes_art import homes_overlay
from .ferry_art import ferry_overlay
from .caverns_art import caverns_overlay

KEYS = ((pg.K_RIGHT, pg.K_d), (pg.K_DOWN, pg.K_s),
        (pg.K_UP, pg.K_w), (pg.K_LEFT, pg.K_a))


def viewport(size):
    w, h = size
    factor = min(w/800, h/600)
    scale = max(1, int(factor)) if factor >= 1 else factor
    r = pg.Rect(0, 0, max(1, round(800*scale)), max(1, round(600*scale)))
    r.center = w//2, h//2
    return r


def button(s, r, label, focus=False, gold=False, disabled=False):
    r = pg.Rect(r)
    if focus:
        # One solid outline around the face and its shadow, so no edge is cut off.
        box(s, IVORY, r.union(r.move(0,3)).inflate(6,6), 13)
    box(s, INK, r.move(0,3), 10)
    box(s, INK, r, 10)
    box(s, '#ab591b' if gold else '#403751', r.inflate(-4,-4), 8)
    top = r.inflate(-6,-10).move(0,-2)
    face = (('#ffdc7d' if focus else GOLD) if gold else '#4a4360' if disabled else
            '#5d5985' if focus else '#484565')
    box(s, face, top, 7)
    line(s, LIGHT if gold else '#756c90', (top.left+8,top.top+1),(top.right-8,top.top+1),2)
    text(s,label,r.centerx,r.centery-2,24 if gold else 18,
         INK if gold else '#c0bcd0' if disabled else IVORY)


def options(g):
    if g.mode == 'pause':
        return ['Resume', 'Sound   ' + ('Off' if g.muted else 'On'),
                'Motion   ' + ('Reduced' if g.reduced else 'Full'),
                'Rebuild courtyard' if g.demo else 'Replay adventure',
                'Show full courtyard' if g.demo else 'Classic worlds',
                'Exit preview' if g.demo else 'Save and exit']
    if g.mode == 'confirm':
        return ['Keep playing', 'Restart adventure']
    return ['Coral', 'Mint']


def menu_rect(g,i):
    if g.mode == 'flag':
        return pg.Rect(235+175*i,514,155,54)
    return pg.Rect(260,(160 if g.mode == 'pause' else 283)+i*58,280,48)


def pick_rect(i):
    return pg.Rect(35+i*62,515,50,50)


BUILD = pg.Rect(577,492,183,61)
PAUSE = pg.Rect(735,14,51,49)
BACK = pg.Rect(730,448,47,36)
PROMPT = pg.Rect(150,535,500,48)


def tray(s, g):
    panel(s,(8,439,784,153))
    stage = g.stage
    op = g.operands
    full = len(op) == 2
    total = sum(op)
    delta = g.target-total
    guided = stage == 0 or g.wrong
    if g.wrong:
        label = f'{abs(delta)} more' if delta > 0 else f'{-delta} too many'
        label += '   •   Swap a stone'
    elif g.repairing:
        label = 'How many are missing?'
    elif stage == 0:
        label = 'Join the boards'
    elif stage == 1:
        label = 'Pick two stones'
    else:
        label = 'Two posts are in place'
    text(s,label,169,473,17)
    for i,v in enumerate(g.choices):
        r = pick_rect(i)
        if v in g.selected:
            box(s,'#399888',r.inflate(6,6),12)
        stone(s,*r.center,v,46)
        if g.focus == i:
            box(s,IVORY,r.inflate(8,8),12,3)
        if v in g.selected:
            circle(s, INK, (r.right-3,r.top+2),11)
            text(s, g.selected.index(v)+1+int(stage==2 or g.repairing),r.right-3,r.top+1,14,CYAN)
    for i in range(2):
        x = 312 + 95*i
        if i < len(op):
            stone(s,x,502,op[i],50)
        else:
            box(s,'#736683',(x-23,479,46,46),9,2)
            text(s,'?',x,500,24)
    text(s,'+',360,500,29)
    text(s,'=',454,500,29)
    result = total if full and guided else g.target if stage == 2 or g.repairing else '?'
    text(s,result,509,500,34,GOLD)
    if guided and full:
        unit = min(54, 235//max(total,g.target))
        for i in range(max(total,g.target)):
            x = 293 + i*unit
            if i >= total:
                box(s,IVORY,(x,541,unit-3,25),3,2)
            else:
                timber(s,x,541,unit-2,25,2 if i < op[0] else 1)
                if i >= g.target:
                    for dx in range(4,unit-9,8):
                        line(s,INK,(x+dx,561),(x+dx+7,546),2)
    else:
        text(s, 'Make ' + str(g.target), 405,553,19,GOLD)
    active = full and not g.wrong
    button(s, BUILD, 'Repair' if g.repairing else 'Build',g.focus == len(g.choices),active,not active)
    text(s,'Enter',667,569,14)
    text(s,'X',753,466,19)
    if g.wrong and not g.repairing and stage == 1 and not any(a+b == 5 and a!=b for a in g.bag for b in g.bag):
        text(s, 'Close to find more stones', 160,580,13,CYAN)


def overlay(s, g):
    if g.mode in ('pause','confirm'):
        shade = pg.Surface((800,600),pg.SRCALPHA)
        shade.fill((12,13,35,155))
        s.blit(shade,(0,0))
        paused = g.mode == 'pause'
        panel(s,(213,66,374,468) if paused else (192,185,416,235))
        text(s,'MathMine' if paused else 'Start over?',400,110 if paused else 222,32,GOLD)
        chapter = {'kingdom':'The Lantern Kingdom','mill':'The Old Mill',
                   'boardwalk':'The High Boardwalk','homes':'Two Homes',
                   'ferry':'The River Ferry','caverns':'The Crystal Caverns'}.get(
            g.previous,'The Lantern Crossing')
        if g.demo:
            chapter = 'Preview (no saves)'
        text(s,chapter if paused else 'Resets the whole adventure.',400,140 if paused else 256,17)
        for i,label in enumerate(options(g)):
            button(s, menu_rect(g,i),label,g.focus == i,g.focus == i)
        return
    if g.mode == 'flag':
        panel(s,(110,444,580,144))
        text(s,'Choose your pennant',400,479,24)
        for i,label in enumerate(options(g)):
            r = menu_rect(g,i)
            button(s,r,label,g.focus == i)
            circle(s,('#fa7358',CYAN)[i],(r.left+23,r.centery-2),8)
        return
    if g.mode == 'kingdom' or g.mode in g.sites:
        dict(kingdom=court_overlay, mill=mill_overlay,
             boardwalk=boardwalk_overlay, homes=homes_overlay,
             ferry=ferry_overlay, caverns=caverns_overlay)[g.mode](s,g,button)
        if g.save_error:
            text(s,'Progress could not be saved',400,81,17,GOLD,True)
        return
    stage = g.shown
    if stage < 3:
        panel(s,(12,12,224,56))
        for i in range(2):
            timber(s,29+i*41,28,12,25,1)
        for y in (34,44):
            line(s,GOLD,(40,y),(71,y),3)
        text(s, 'Make '+str(TARGETS[stage-int(g.repairing)]),154,39,27,IVORY,True)
        if stage:
            panel(s,(245,17,110,46))
            text(s,'Repair' if g.repairing else PARTS[stage],300,40,19,GOLD)
        if g.misses and g.mode == 'tray':
            piece = 'board' if stage == 1 else 'rope'
            if g.repairing:
                hint = 'You solved it! Fix the ' + PARTS[stage-1].lower() + ' to finish.'
            elif not g.damage:
                hint = 'Try again! Another miss loosens a ' + piece + '.'
            elif g.damage == 1:
                hint = 'One ' + piece + ' came loose. Solve this to fix it.'
            else:
                hint = 'Two pieces loose. The rest are safe.'
            panel(s,(365,14,426,52))
            text(s,hint,578,39,17,CYAN if g.repairing else GOLD)
    if g.mode == 'tray':
        progress = min(1, (g.now-g.changed)/150)
        if progress == 1 or g.reduced:
            tray(s,g)
        else:
            layer = pg.Surface((800,600),pg.SRCALPHA)
            tray(layer,g)
            s.blit(layer,(0,round(154*(1-progress)**3)))
    elif g.mode == 'field':
        panel(s,PAUSE)
        for x in (751,765):
            box(s,IVORY,(x,29,6,19),1)
        if g.bag and stage < 2:
            for i,v in enumerate(g.bag):
                if i < len(g.bag)-1 or g.reduced or g.now-g.pickup >= 350:
                    stone(s,693-49*i,41,v,40)
        prompt = ''
        if g.now < g.notice_until and g.notice:
            prompt = g.notice
        elif g.crossed:
            prompt = 'Follow the millwright to the old mill   •   Space'
        elif stage == 3 and not g.follow:
            prompt = 'Cross the bridge to meet your friend'
        elif stage < 3:
            if near(g.cell) and len(g.bag) >= 2:
                prompt = 'Space   •   ' + (
                    'Repair the '+PARTS[stage-1].lower() if g.repairing else
                    'Build the '+PARTS[stage].lower() if stage != 2 else 'Build posts')
            elif len(g.bag) >= 2:
                prompt = 'Go to the bridge   •   Space'
            elif not g.steps or g.now-g.changed > 4000:
                prompt = 'Arrow keys or click to collect stones'
        if prompt:
            panel(s,PROMPT)
            text(s,prompt,400,558,18)
    if g.save_error:
        panel(s,(257,72,286,42))
        text(s,'Progress could not be saved',400,92,17,GOLD)


def activate(g, i):
    if g.mode == 'tray':
        g.select(i)
    elif g.mode == 'flag':
        g.flag = i
        g.enter('field')
        g.cue('correct')
        g.save()
    elif g.mode == 'confirm':
        if i:
            g.reset()
            g.new_numbers()
            g.save()
        else:
            g.enter('pause')
    elif g.mode == 'pause':
        if i == 0:
            g.mode = g.previous
            g.focus = 0
        elif i in (1,2):
            if i == 1:
                g.muted = not g.muted
            else:
                g.reduced = not g.reduced
            g.save()
        elif g.demo and i in (3,4):
            g.restart_preview(complete=i==4)
        elif i == 3:
            g.enter('confirm')
        else:
            return 'classic' if i == 4 else 'quit'


def escape(g):
    if g.mode == 'tray':
        g.enter('field')
    elif g.mode in ('confirm','pause'):
        activate(g,0)
    else:
        g.previous = g.mode
        g.mode, g.focus = 'pause', 0


def keydown(g, key):
    if g.mode == 'kingdom':
        return g.court.key(g,key)
    if g.mode in g.sites:
        return g.sites[g.mode].key(g,key)
    if key == pg.K_ESCAPE:
        escape(g)
    elif g.mode == 'field':
        if key in (pg.K_SPACE,pg.K_e,pg.K_RETURN):
            if g.crossed:
                g.mill.enter(g)
                return
            g.station()
        for i,pair in enumerate(KEYS):
            if key in pair:
                g.route.clear()
                g.interact = False
                g.route.append(i)
    elif g.mode != 'build':
        count = len(g.choices)+1 if g.mode == 'tray' else len(options(g))
        if key in (pg.K_RIGHT, pg.K_DOWN, pg.K_TAB):
            g.focus = (g.focus+1)%count
        elif key in (pg.K_LEFT,pg.K_UP):
            g.focus = (g.focus-1)%count
        elif key in (pg.K_RETURN,pg.K_SPACE):
            return activate(g,g.focus)
        elif g.mode == 'tray' and key-pg.K_0 in g.choices:
            activate(g,g.choices.index(key-pg.K_0))  # the number on the stone


def click(g, point):
    x,y = point
    if g.mode == 'kingdom':
        return g.court.click(g,point)
    if g.mode in g.sites:
        return g.sites[g.mode].click(g,point)
    if g.mode == 'field':
        if PAUSE.collidepoint(point):
            escape(g)
        elif PROMPT.collidepoint(point) and g.crossed:
            g.mill.enter(g)
        elif PROMPT.collidepoint(point) and len(g.bag) >= 2:
            g.station()
        elif 154 <= x <= 324 and 110 <= y < 258 and g.stage < 3:
            g.go((7,8),True)
        elif 377 <= x <= 710 and 276 <= y <= 395 and g.stage < 3:
            g.go((11,10),True)
        else:
            for cell in g.ground:
                px,py = feet(cell)
                if abs(x-px) <= 29 and abs(y-py+25) <= 31:
                    g.go(cell)
                    return
            g.go((x//32,y//32))
    elif g.mode == 'tray':
        if not g.reduced:
            progress = min(1, (g.now-g.changed)/150)
            point = x,y-round(154*(1-progress)**3)
        if BACK.collidepoint(point):
            escape(g)
        elif BUILD.collidepoint(point):
            g.submit()
        else:
            for i in range(len(g.choices)):
                if pick_rect(i).collidepoint(point):
                    g.select(i)
    elif g.mode != 'build':
        for i in range(len(options(g))):
            if menu_rect(g,i).collidepoint(point):
                return activate(g,i)


def audio():
    sound = SoundManager()
    sound.init()
    if sound.enabled:
        def bells(notes):
            # Overlap the decay of each note with the next bell.
            track = [0.] * (len(notes)*6600 + 22050)
            for j,hz in enumerate(notes):
                for i,v in enumerate(_tone(hz,480,.135)):
                    track[j*6600+i] += v * math.exp(-i/7300)
            return _make_wav(track)
        sound.sounds.update(chime=bells([523,784,988,1175]),
                            festival=bells([392,523,659,784,1047,988,784,880,1047,1319,1568]))
        sound.sounds.update(select=_make_wav(_tone(587,65,.12)),
                            loose=_make_wav(_sweep(390,145,185,.14)),
                            wood=_make_wav(_sweep(360,115,75,.18)),
                            miss=_make_wav(_tone(294,130,.14)))
    return sound


def run(save_path=None, *, kingdom_demo=False):
    pg.init()
    pg.display.set_caption('MathMine  |  ' + ('Kingdom preview (no saves)' if kingdom_demo
                                             else 'The Lantern Crossing'))
    window = pg.display.set_mode((800,600), pg.RESIZABLE)
    screen = pg.Surface((800,600))
    painter = Painter()
    sound = audio()
    game = Scene.preview(sound.play) if kingdom_demo else Scene(save_path or ROOT/'saves'/'lantern.json',sound.play)
    if game.path and not game.path.exists():
        game.use_numbers(random.randrange(VARIANTS))  # a new player
    clock = pg.time.Clock()
    while True:
        dt = min(80,clock.tick(60))
        for event in pg.event.get():
            action = None
            if event.type == pg.QUIT:
                action = 'quit'
            elif event.type == pg.KEYDOWN and not getattr(event, 'repeat', False):
                action = keydown(game,event.key)
            elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                r = viewport(window.get_size())
                if r.collidepoint(event.pos):
                    action = click(game,((event.pos[0]-r.x)*800//r.w,(event.pos[1]-r.y)*600//r.h))
            if action:
                game.save()
                return action
        keys = pg.key.get_pressed()
        direction = next((i for i,pair in enumerate(KEYS) if any(keys[k] for k in pair)),None)
        game.update(dt,direction)
        painter.draw(screen,game)
        overlay(screen,game)
        window.fill(INK)
        r = viewport(window.get_size())
        window.blit(screen if r.size == (800,600) else pg.transform.scale(screen,r.size),r)
        pg.display.flip()

