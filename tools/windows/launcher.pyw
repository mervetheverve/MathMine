"""Installed entry point. Runtime files and saves live in separate directories."""
import os
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE.parents[1]  # MathMine/versions/<build>
sys.dont_write_bytecode = True
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'


def start():
    # Classic uses relative paths for saves. All asset paths use __file__.
    os.chdir(HOME)
    from lantern.play import run
    import pygame
    if run(HOME / 'saves' / 'lantern.json') == 'classic':
        from main import Game
        Game().run()
    pygame.quit()


if __name__ == '__main__':
    try:
        start()
    except Exception:
        import ctypes
        log = HOME / 'startup-error.txt'
        try:
            log.write_text(traceback.format_exc(), encoding='utf-8')
            detail = 'Details saved in ' + str(log)
        except OSError:
            detail = traceback.format_exc()[-500:]
        ctypes.windll.user32.MessageBoxW(None, 'MathMine could not start.\n' + detail,
                                        'MathMine', 16)
        sys.exit(1)

