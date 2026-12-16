"""Invoked only through verify.ps1 with the packaged runtime in a clean fixture."""
import sys
import traceback
from pathlib import Path

with Path(sys.argv[1]).open('w',encoding='utf-8') as log:
    try:
        import runpy
        import pygame as pg
        folder = Path(sys.executable).parent
        assert all(Path(p).is_relative_to(folder) for p in sys.path), sys.path
        assert folder.parent.name == 'versions' and folder.parents[2].name.startswith('MM Test ')
        print(sys.version, pg.__file__, file=log)
        import main
        from lantern.scene import Scene
        from systems.profiles import Profiles

        player = Profiles('saves').create('star', 'Tester')

        # Choose the only player, send Space, allow the character to reach the landing, build and quit.
        def events():
            events.frame += 1
            if events.frame == 1:
                return [pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN)]
            if events.frame in (2, 101):
                return [pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)]
            if events.frame >= 161:
                return [pg.event.Event(pg.QUIT)]
            return []

        events.frame = 0
        pg.event.get = events
        runpy.run_path(str(folder/'launcher.pyw'), run_name='__main__')
        assert Scene(player.lantern).splits == [1]
        pg.init()
        g = main.Game(str(player.classic))
        g.new_game()
        g.load_biome('stacklands')
        g._update()
        g._draw()
        g.save_game()
        assert g.save_manager.has_save()
        assert not (folder/'saves').exists()
        print('Packaged entry point, first build, Classic render, both saves OK',file=log)
    except BaseException:
        traceback.print_exc(file=log)
        sys.exit(1)

