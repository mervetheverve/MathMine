"""Render the playable crossing with scripted input and no disk save.
python tools/preview_crossing.py [--movie] [--kingdom | --repairs | --details] [--out DIRECTORY]
Requires FFmpeg on PATH only for --movie. Captures Pygame audio cues in software.
"""
import argparse
from array import array
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.update(SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy',
                  PYGAME_HIDE_SUPPORT_PROMPT='1')
import pygame as pg
from lantern.play import (Scene, Painter, audio, overlay, click, keydown,
                          pick_rect, menu_rect, BUILD)
from lantern.scene import feet


def details(output):
    """Short, silent reel of the actual idle animations at 1x and 2x."""
    output.mkdir(exist_ok=True, parents=True)
    pg.init()
    screen = pg.display.set_mode((800,600))
    painter = Painter()
    game = Scene.preview()
    game.update(1000)
    try:
        with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo',
                 '-pix_fmt','rgb24','-s','800x600','-r','50','-i','-','-an',
                 '-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p',
                 '-movflags','+faststart',str(output/'MathMine-Moonlight.mp4')],
                 stdin=subprocess.PIPE) as proc:
            for crop in (None,(0,0),(200,0),(400,113),None):
                for _ in range(150):
                    game.update(20)
                    painter.draw(screen,game)
                    frame = (pg.transform.scale(screen.subsurface((*crop,400,300)),(800,600))
                             if crop else screen)
                    proc.stdin.write(pg.image.tobytes(frame,'RGB'))
        if proc.returncode:
            raise RuntimeError('video encoder failed')
    finally:
        pg.quit()


def play_court(game, wait):
    from lantern.kingdom import label_rect, answer_rect
    game.restore(dict(bag=[],splits=[1,1,2],crossed=True))
    wait(920)
    keydown(game,pg.K_SPACE)
    wait(2140,'moon')
    court = game.court
    for site in range(3):
        click(game,label_rect(site).center)
        wait((2180,2980,2440)[site], 'drops' if site==1 else None)
        for stage in range(2):
            assert court.phase=='puzzle' and court.site==site
            q = court.task
            click(game,answer_rect(q.choices.index(q.answer)).center)
            wait(2560 if stage==0 else 3620)
    assert court.phase=='egg'
    wait(660,'egg')
    click(game,(451,329))
    wait(1740,'hatch')
    wait(2340,'festival')
    wait(4160,'kingdom')
    click(game,(557,451))
    wait(1440)
    click(game,(250,435))
    wait(3320)
    assert court.hatched and court.phase=='roam'


def play(output, movie, repairs=False, kingdom=False):
    pg.init()
    screen = pg.display.set_mode((800,600))
    painter = Painter()
    sound = audio()
    rate, bits, channels = pg.mixer.get_init()
    assert bits == -16 and sound.enabled
    samples = array('h')
    output.mkdir(exist_ok=True, parents=True)
    game = Scene()
    def cue(name):
        index = round((game.now+game.court.now)*rate/1000)*channels
        data = memoryview(sound.sounds[name].get_raw()).cast('h')
        samples.extend([0]*max(0,index+len(data)-len(samples)))
        for i, sample in enumerate(data, index):
            samples[i] = min(32767,max(-32768,samples[i]+sample))

    game.sound = cue
    with tempfile.TemporaryDirectory() as td:
        video, track = Path(td)/'game.mp4', Path(td)/'game.wav'
        if movie:
            proc = subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo',
                '-pix_fmt','rgb24','-s','800x600','-r','50','-i','-','-an','-c:v',
                'libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p',str(video)],
                stdin=subprocess.PIPE)

        def wait(ms, name=None):
            for _ in range(ms//20):
                game.update(20)
                painter.draw(screen,game)
                overlay(screen,game)
                if movie:
                    proc.stdin.write(pg.image.tobytes(screen,'RGB'))
            if name and (not repairs or name.startswith('repair')):
                pg.image.save(screen, output/(('' if kingdom else 'live-')+name+'.png'))

        def collect(v):
            tile = next(c for c,n in game.ground.items() if n == v)
            x,y = feet(tile)
            click(game,(x,y-25))
            wait(158*(abs(game.cell[0]-tile[0])+abs(game.cell[1]-tile[1]))//20*20+440)
            assert v in game.bag

        def choose(v):
            click(game,pick_rect(game.choices.index(v)).center)
            wait(540)

        try:
            if kingdom:
                play_court(game, wait)
            else:
                wait(1320,'start')
                collect(1)
                collect(2)
                click(game,(410,340))
                wait(1380,'build')
                click(game,BUILD.center)
                wait(1680,'rail')
                collect(2)
                collect(1)
                collect(3)
                click(game,(409,340))
                wait(2100)
                choose(1)
                choose(3)
                click(game,BUILD.center)
                wait(1380,'miss')
                if repairs:
                    choose(2)
                    click(game,BUILD.center)
                    wait(400,'repair-fall')
                    wait(1300)
                    choose(4)
                    click(game,BUILD.center)
                    wait(1280,'repair-deck')
                    choose(1)
                else:
                    choose(1)
                    choose(2)
                click(game,BUILD.center)
                wait(1960,'posts')
                if repairs:
                    for v in (1,3,1):
                        choose(v)
                        click(game,BUILD.center)
                        wait(1260)
                    choose(2)
                    click(game,BUILD.center)
                    wait(1400,'repair-rope')
                choose(2)
                click(game,BUILD.center)
                wait(1480)
                assert game.mode == 'flag'
                click(game,menu_rect(game,0).center)
                wait(780)
                click(game,(730,347))
                wait(960,'walk')
                wait(1000,'win')
                wait(1120)
                assert game.crossed
        finally:
            if movie:
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError('video encoder failed')
        if movie:
            with wave.open(str(track),'wb') as wav:
                wav.setparams((channels,2,rate,0,'NONE','not compressed'))
                wav.writeframes(samples.tobytes())
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(video),
                            '-i',str(track),'-c:v','copy','-c:a','aac','-af','apad',
                            '-shortest','-movflags','+faststart',
                            str(output/('MathMine-Kingdom.mp4' if kingdom else 'MathMine-Repairs.mp4' if repairs else 'MathMine-Crossing.mp4'))],check=True)
        print(f'{(game.now+game.court.now)/1000:.2f}s, crossed, splits {game.splits}, saved to {output}')
    pg.quit()


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--movie',action='store_true')
    mode = args.add_mutually_exclusive_group()
    mode.add_argument('--kingdom',action='store_true')
    mode.add_argument('--details',action='store_true',help='Record silent 2x courtyard close-ups')
    mode.add_argument('--repairs',action='store_true')
    args.add_argument('--out',type=Path,default=ROOT/'docs'/'art-direction')
    opts = args.parse_args()
    if opts.details:
        details(opts.out)
    else:
        play(opts.out,opts.movie,opts.repairs,opts.kingdom)

