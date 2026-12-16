"""Native 800 x 600 scene layers. Time in ms, independent of the gameplay clock."""
from functools import lru_cache
from math import sin, cos, pi, tau
import pygame as pg
from pygame.draw import line, lines, circle, ellipse, polygon

from .scene import ASSETS
from .art import (INK, LIGHT, GOLD, IVORY, CYAN, panel, text, box, atlas, star)
from .kingdom import (TREE, MILL, CASTLE, NAMES, RETURN, ACTION, COURT_PAUSE,
                      answer_rect, label_rect)


def point(x,y):
    return round(x),round(y)


@lru_cache(maxsize=48)
def lamp(r,color):
    surface = pg.Surface((2*r,2*r))
    for i in range(r,0,-1):
        power = (1-i/r)**2
        circle(surface,tuple(round(c*power) for c in color),(r,r),i)
    return surface


def light(s,x,y,r,color=(145,78,15),amount=1):
    # Add light only in the immediate vicinity of the source.
    src = lamp(r,color)
    if amount != 1:
        src = src.copy()
        src.fill((max(0,min(255,int(255*amount))),)*3,special_flags=pg.BLEND_RGB_MULT)
    s.blit(src,(int(x)-r,int(y)-r),special_flags=pg.BLEND_RGB_ADD)


def fire(t,seed):
    """Bounded, independently phased drafts, flame flutter and slow embers."""
    return (.54 + .19*sin(t/335+seed*9) + .13*sin(t/102+seed*5.1)
            + .09*sin(t/56+seed*2.1) + .05*sin(t/702+seed))


def river(s,t):
    # Lip, narrow fall and broad lower pool in the new background plate.
    for x0,y0,x1,y1,width in ((784,197,765,254,15),(748,263,740,334,34)):
        for i in range(width//2):
            u = (i+.5)/(width//2)
            # The current accelerates as it leaves the lip.
            phase = (i*.618+t/(550+i%5*43))%1
            def pos(f):
                d = .26*f+.74*f*f
                x = x0+(x1-x0)*f + (u-.5)*width + 1.7*sin(f*6+t/310+i)
                return point(x,y0+d*(y1-y0))
            color = ('#8bfffa','#c8f8ff','#299ae0','#f9ffff','#60efff')[i%5]
            trail = [pos(max(0,phase-k*.054)) for k in range(5)]
            if i%3==1:
                lines(s,'#158dc5',False,[(x+2,y) for x,y in trail],2)
            lines(s,color,False,trail,1+(i%4==1))
            if i%5 == 0 and .24<phase<.82:
                x,y = pos(phase)
                a = sin((phase-.24)*pi/.58)**2
                light(s,x,y,15,(98,165,211),a)
                star_white(s,x,y,round(5*a))
        for i in range(16):
            p = (t/(500+i%4*87)+.271*i)%1
            x = x1+width*.56*sin(i*9)+(p*13*cos(i))
            y = y1-(5+i%7)*4*p*(1-p)
            circle(s,'#defdff' if i%3 else CYAN,point(x,y),1+(i%5==0))
        for i in range(3):
            p = (t/1600+i/3)%1
            w = round(width+30*p)
            pg.draw.arc(s,'#acfcff' if p<.5 else '#40b6ed',
                        (x1-w//2,y1-4+int(5*p),w,7),pi,1.9*pi,1)
    # A broken, wandering trail of reflected moonlight between the lily pads.
    for i in range(12):
        p = (i+t/370)%12
        x,y = point(727+4*sin(p*.5+t/520),346+4.3*p)
        w = round(2+(1+sin(t/240+2.2*i))*p*.41)
        light(s,x,y,12,(86,155,210),.7*sin(p*pi/12))
        line(s,'#b0e8ff' if w<5 else '#fff7d9',(x-w,y),(x+w,y))
    for i in range(19):
        x = 675+i*43%109
        y = 365+(i*31)%34
        a = sin(i*23+t/389)
        if a>0:
            line(s,'#bdf9ff',(x,y),(x+int(a*10),y),1)
        if a>.91:
            star_white(s,x,y,round((a-.91)*50))


def star_white(s,x,y,r):
    if r<1:
        return
    x,y=point(x,y)
    line(s,'#defaff',(x-r,y),(x+r,y))
    line(s,'white',(x,y-r-1),(x,y+r+1))
    if r>3:
        circle(s,'white',(x,y),1)


def wheel(s,t,level):
    x,y = 688,278
    angle = t/1980 if level==2 else 0
    for radius,col in ((48,INK),(46,'#8f4524'),(43,'#e49a42'),(40,INK)):
        circle(s,col,(x,y),radius,3)
    for i in range(10):
        a = angle+tau*i/10
        ux,uy = cos(a), sin(a)
        def p(d,w):
            return point(x+d*ux-w*uy,y+d*uy+w*ux)
        line(s, INK, (x,y),p(42,0),7)
        line(s, '#d97638', (x,y),p(42,0),4)
        if level==2:
            shape=[p(44,-6),p(53,-7),p(53,7),p(44,6)]
            polygon(s,'#b66132',shape)
            lines(s,INK,True,shape,2)
            line(s,'#ffd684',p(52,-5),p(52,5),2)
            if uy>.6:
                circle(s,CYAN,p(54,0),2)
    for r,c in ((13,INK),(11,'#ac5527'),(8,GOLD),(5,'#733341'),(2,IVORY)):
        circle(s,c,(x,y),r)
    if level==2 and t:
        for i in range(12):
            u = (t/850+i/12)%1
            circle(s,CYAN,point(x+sin(i*23)*23-17*u,y+46+23*u*u),1)


# Holes in the source atlas occupied by cloth. Keep the architectural poles.
POLES = ((274,322),(499,132),(968,132),(1171,322))


def flags(s,t,style):
    # A pinned leading edge, phase lag along the fabric and a gust common to all towers.
    gust = .7+.25*sin(t/960)+.05*sin(t/200)
    for j,(px,py) in enumerate(POLES):
        x,y=184+px*432/1536,3+py*288/1024
        phase=t/355-j*.5
        def cloth(u,v):
            lift = u*gust*(5.5*sin(phase-6*u)+2*sin(phase*1.7-10*u))-4*u
            return point(x+2+33*u,y+lift+v*(15-6*u))
        for i in range(16):
            a,b=i/16,(i+1)/16
            col = (('#c72852','#ed4251','#ff7256'),('#177779','#23a692','#55dbac'))[style]
            shade = round(1+sin(phase-a*6))
            polygon(s,col[shade],[cloth(a,0),cloth(b,0),cloth(b,1),cloth(a,1)])
            line(s,LIGHT,cloth(a,0),cloth(b,0))
            line(s,'#571f3a',cloth(a,1),cloth(b,1),2)
        polygon(s,LIGHT,[cloth(u,v) for u,v in ((.4,.14),(.45,.41),(.61,.5),
                (.45,.59),(.4,.88),(.35,.59),(.19,.5),(.35,.41))])
    # The two heavier gate banners barely stir.
    for x in (327,473):
        offset = 2*sin(t/480+x)
        y=211
        shape=[(x,y),(x+16,y),(x+16+offset,y+35),(x+8+offset,y+28),(x+offset,y+35)]
        polygon(s,('#ce2747','#127976')[style],shape)
        lines(s,GOLD,True,shape,1)
        star(s,x+8+offset/2,y+13,5)


def vines(s,t,p):
    """Grow branches in discrete forks, followed by a burst of blossom."""
    for i in range(7):
        angle = (i-3)*.33
        origin = (117,266)
        for k in range(1,1+int(12*p)):
            q = k/12
            dx = sin(angle)*q*87+4*sin(q*9+i)
            end = point(117+dx,266-(96+20*sin(i*9))*q*cos(angle))
            line(s,'#382141',origin,end,7)
            line(s,'#ac703f',origin,end,3)
            if k>4:
                circle(s,'#164054',end,10)
                circle(s,'#2a9c78',end,8)
                circle(s,'#81cd67',(end[0]-3,end[1]-3),4)
                if k%4==0:
                    circle(s, '#ff95bc',end,4)
                    light(s,*end,17,amount=.5+.4*sin(t/430+i))
            origin=end


def lanterns(s,t,amount):
    for side in (-1,1):
        last=None
        for j in range(10):
            u=j/9
            x,y=point(400+side*(65+184*u),170+28*u+32*sin(pi*u))
            if last:
                line(s,INK,last,(x,y),2)
            last=x,y
            line(s,GOLD,(x,y),(x,y+6))
            box(s,INK,(x-4,y+5,9,12),3)
            if j<amount:
                box(s,'#ff932b',(x-3,y+6,7,10),2)
                box(s,LIGHT,(x-2,y+7,5,7),2)
                light(s,x,y+10,24,amount=.56+.4*fire(t,j+side))


def fireworks(s,t):
    for i,(x,y,color) in enumerate(((202,98,'#8dfff0'),(612,101,'#ff8bc8'),
                                     (347,80,GOLD),(532,143,'#c5b7ff'),(116,122,'#ffcc64'))):
        offset = t-560*i
        if not 0 <= offset < 2000:
            continue
        if offset < 430:
            star_white(s,x,y+round(164*(1-offset/430)**2),4)
            continue
        u=(offset-430)/1570
        for k in range(30):
            a=tau*k/30
            d=(48+16*sin(k*2.4+i))*(1-(1-u)**3)
            bx=x+cos(a)*d
            by=y+sin(a)*d+44*u*u
            if u<.56:
                tail = d*(.38-u*.6)
                line(s,color,point(bx,by),point(bx-tail*cos(a),by-tail*sin(a)-6*u))
            light(s,bx,by,11,pg.Color(color)[:3],1-u)
            if u<.83:
                circle(s,color,point(bx,by),2 if u<.45 else 1)
            if u<.5 and k%4==0:
                star_white(s,bx,by,3)


class CourtyardArt:
    def __init__(self):
        def sprite(name,size):
            img = pg.image.load(ASSETS/(name+'.png')).convert_alpha()
            return pg.transform.smoothscale(img,size)
        self.sky = sprite('courtyard',(800,600)).convert()
        self.tree = sprite('grove',(222,277))
        self.castle = sprite('palace',(432,288))
        for x,y in POLES:
            self.castle.fill((0,0,0,0),(round(x*432/1536)+2,round(y*288/1024)-6,35,21))
        self.pet = atlas('hatchling',2,.252)
        self.window_shades = {}
        for w,h in ((7,13),(6,11),(4,8),(3,7)):
            patch = pg.Surface((w,h),pg.SRCALPHA)
            box(patch,'#7f280a',(0,0,w,h),3)
            self.window_shades[w] = patch

    def fires(self,s,t):
        # Each hearth lights three windows. Preserve the painted mullions.
        for j,(x,y,w,span) in enumerate(((93,87,7,17),(158,129,6,14))):
            a = fire(t,j+1)
            for i in (-1,0,1):
                pane = w-3 if i else w
                patch = self.window_shades[pane]
                strength = .8*a+.2*fire(t,3+j*3+i)
                patch.set_alpha(int(214-200*strength))
                px,py = x+i*span,y+abs(i)*2
                for d in (-1,1):
                    s.blit(patch,patch.get_rect(center=(px+d*((pane+1)//2),py)))
                light(s,px,py,19,(190,125,32),strength)
            light(s,x,y+2,57,(176,76,11),a)
            light(s,x,y+14,38,(161,71,10),.85*a)
        for x,y in ((93,123),(111,173),(110,230)):
            light(s,x,y,19,amount=fire(t,x))

    def draw(self,s,g,painter):
        c=g.court
        t = 0 if g.reduced else c.now
        s.blit(self.sky,(0,0))
        river(s,t)
        for i in range(30):
            x,y = 198+i*161%580, 10+i*13%97
            a = sin(t/670+i*31)
            if a>.53:
                star_white(s,x,y,round(7*(a-.53)))
        for x,y in ((265,191),(521,212),(674,175),(76,457),(722,513)):
            light(s,x,y,39,amount=fire(t,x))
        tree,mill,castle=c.levels
        reveal = c.phase=='reveal' and not g.reduced
        p = min(1,c.age/(840 if c.dropped else 1530 if c.levels[c.site]==2 else 950)) if reveal else 1
        p = p*p*(3-2*p)
        site = c.site if reveal else None
        fill = 1-p if c.dropped else p
        if castle==2:
            height = int(288*fill) if site==CASTLE else 288
            s.blit(self.castle,(184,291-height),(0,288-height,432,height))
            if height==288:
                flags(s,t,g.flag)
                for x,y in ((400,64),(400,185),(356,219),(443,219),(400,245)):
                    light(s,x,y,45,amount=.55+.37*sin(t/470+x+y))
                star_white(s,400,64,round(7+3*sin(t/290)))
        if tree==1 or (tree==0 and site==TREE) or (tree==2 and site==TREE and p<.63):
            vines(s,t,fill if tree!=2 else 1)
        if tree==2:
            height = round(277*fill) if site==TREE else 277
            s.blit(self.tree,(5,282-height),(0,277-height,222,height))
            if height==277:
                self.fires(s,t)
        if mill or site==MILL:
            if site==MILL and mill<2:
                if abs(fill)>.01:
                    prev=s.get_clip()
                    s.set_clip((628,332-round(110*fill),122,113))
                    wheel(s,0,1)
                    s.set_clip(prev)
            else:
                wheel(s,t,mill)
        if castle or site==CASTLE:
            lanterns(s,t,round(10*fill) if site==CASTLE and castle<2 else 10)
        if reveal:
            x,y=((117,267),(681,280),(400,270))[site]
            h=(256,78,257)[site] if c.levels[site]==2 else 94
            for i in range(38):
                phase = (t/830+i*.618)%1
                dx = (160 if site==CASTLE else 84)*sin(i*7.3+phase)
                xx,yy=x+dx,y-fill*h+24*cos(i)-36*phase
                light(s,xx,yy,16,(195,110,40),1-phase)
                if i%3==0:
                    star(s,xx,yy,round(5*(1-phase)))
        if c.phase=='festival' and not g.reduced:
            fireworks(s,c.age)
        # Fireflies drift in small loops at the edges of the clearing.
        for i in range(52):
            a = sin(t/573+i)
            x = 24+(i*197)%744+12*cos(t/1387+i)
            y = 260+(i*53)%254+9*sin(t/1053+2*i)
            if a>.1:
                light(s,x,y,12,(114,166,35),a)
                circle(s,'#ffff9e',point(x,y),1)
        self.actors(s,c,t,painter,g.reduced)
        if c.phase=='bloom' and not g.reduced:
            x,y = ((125,185),(678,269))[c.site]
            for i in range(28):
                p = c.age/1600
                star(s,x+120*p*sin(i),y-135*p+62*p*p+46*cos(i*23),4*(1-p))
        if not g.reduced and c.now-c.arrival<650:
            shade=pg.Surface((800,600))
            shade.fill(INK)
            shade.set_alpha(round(240*(1-(c.now-c.arrival)/650)**2))
            s.blit(shade,(0,0))

    def actors(self,s,c,t,painter,reduced):
        x,y=point(*c.pos)
        moving = bool(c.destination or c.walking) and not reduced
        row = (0,1,2,0)[c.facing]
        frame = row*4
        if moving:
            frame += ((1,2,3,0) if not row else (1,0,2,0))[int(t//76)%4]
        if c.phase=='festival' and c.age<600 and not reduced:
            frame=14
        flip = c.facing==3
        if c.phase in ('hatching','egg','festival'):
            flip=False
            if frame!=14:
                frame=0
        s.blit(painter.shadow,(x-28,y-7))
        image=painter.hero[frame][flip]
        lift = round(3*abs(sin(t/97))) if moving else round(sin(t/430))
        if frame==14:
            lift=round(19*sin(pi*c.age/600))
        s.blit(image,image.get_rect(midbottom=(x,y-lift)))
        bx,by=point(*c.beetle)
        by+=round(5*sin(t/272))
        sprite=painter.friend[4+int(t//82)%4][1]
        s.blit(sprite,sprite.get_rect(center=(bx,by)))
        light(s,bx-13,by+5,31)
        if c.phase in ('egg','hatching'):
            age = c.age if c.phase=='hatching' else 0
            index = sum(age>=a for a in (470,1030,1530,2170))
            if reduced:
                index=4 if c.hatched else 0
            shake = (3*sin(t/33) if 60<age<1030 else sin(t/330)) if t else 0
            light(s,451,320,96,(60,175,157),.82+.16*sin(t/180))
            image = self.pet[index][0]
            s.blit(painter.shadow,(423,361))
            s.blit(image,image.get_rect(midbottom=(451+round(shake),367)))
            if not reduced and age>2070:
                for i in range(15):
                    d = (age-2070)/650
                    star(s,451+79*d*sin(i*2.4),330+69*d*cos(i*2.4),6*(1-d))
        elif c.hatched:
            dx,dy=point(*c.dragon)
            frame = 6+int(t//128)%2 if moving else int(t%3100<440)+4
            sprite = self.pet[frame][0]
            lift = 30+round(4*sin(t/133)) if moving else 0
            s.blit(painter.shadow,(dx-28,dy-7))
            s.blit(sprite,sprite.get_rect(midbottom=(dx,dy-lift)))

def court_overlay(s,g,button):
    c=g.court
    if c.phase in ('roam','egg'):
        panel(s,COURT_PAUSE)
        for x in (-10,4):
            box(s,IVORY,(COURT_PAUSE.centerx+x,24,6,19),1)
    if c.phase=='roam':
        button(s,RETURN,'Bridge')
        for i in (TREE,MILL,CASTLE):
            if c.levels[i]<2 and (i!=CASTLE or c.unlocked):
                button(s,label_rect(i),NAMES[i],gold=True)
        if c.now < c.locked_until:
            label='Castle locked. Finish the '+('mill' if c.levels[TREE]==2 else
                   'tree' if c.levels[MILL]==2 else 'tree and mill')
        elif c.hatched:
            label='Replay the lantern festival'
        elif c.complete:
            label='Wake the dragon egg'
        elif c.unlocked:
            label='Space   •   Awaken the castle'
        elif not any(c.levels):
            label='Choose the tree or the mill'
        else:
            label='Space   •   '+NAMES[c.next_site]
        button(s,ACTION,label,False,False)
    elif c.phase=='egg':
        button(s,ACTION,'Tap the egg!',True,True)
    elif c.phase=='puzzle':
        q=c.task
        panel(s,(14,428,772,159))
        text(s,q.title,211,462,22,GOLD)
        text(s,'Choose the missing number',553,461,18)
        text(s,'X',751,459,19)
        op='+' if q.goal>q.start else '-'
        choice='?' if c.failed is None else q.choices[c.failed]
        target=q.goal if c.failed is None else q.result(choice)
        text(s,f'{q.start}  {op}  {choice}  =  {target}',207,505,29)
        for i in range(3):
            button(s,answer_rect(i),str(q.choices[i]),i==c.focus,gold=i!=c.failed,disabled=i==c.failed)
        if c.failed is None:
            # Filled units are the known quantity. Holes or hatched units
            # represent additions or removals the child can count.
            slots=max(q.goal,q.start)
            for i in range(slots):
                x=208+(i-(slots-1)/2)*23
                col = CYAN if i<min(q.goal,q.start) else GOLD
                circle(s,col,point(x,551),8,0 if col==CYAN else 2)
                if op=='-' and col==GOLD:
                    line(s,GOLD,point(x-6,557),point(x+6,545),2)
        else:
            diff=q.goal-target
            msg = f'{diff} short' if diff>0 else f'{-diff} too many'
            if c.levels[c.site]:
                msg+='   •   Next miss undoes a step'
            else:
                msg+='   •   Try again'
            text(s,msg,208,551,16,CYAN)
    elif c.phase=='reveal':
        label = ('One step came loose. Try again!' if c.dropped else
                 ('The treehouse is glowing!', 'The wheel is turning!', 'The castle awakens!')[c.site]
                 if c.levels[c.site]==2 else ('A sapling!', 'The wheel is ready!', 'The gate lights up!')[c.site])
        panel(s,(185,520,430,56))
        text(s,label,400,547,22,GOLD)

