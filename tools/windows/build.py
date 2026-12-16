"""Build the offline, current-user Windows x64 installer from a local CPython 3.13."""
from pathlib import Path
import io
import os
import platform
import struct
import subprocess
import sys
import zipfile

os.environ.update(PYGAME_HIDE_SUPPORT_PROMPT='1', SDL_VIDEODRIVER='dummy',
                  SDL_AUDIODRIVER='dummy')
import pygame as pg

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
WORK = ROOT / '.build'
OUT = ROOT / 'releases' / 'MathMine-Setup.exe'
PY = Path(sys.base_prefix)
GAME = Path(pg.__file__).parent


def icon():
    """Encode the front-facing player from the shipped sprite atlas as a Windows icon."""
    pg.display.init()
    pg.display.set_mode((1, 1))
    atlas = pg.image.load(ROOT / 'assets/lantern/explorer.png').convert_alpha()
    w, h = atlas.get_width()//4, atlas.get_height()//4
    frame = atlas.subsurface((0,h,w,h))
    frame = frame.subsurface(frame.get_bounding_rect(min_alpha=90))
    sizes = (16, 24, 32, 48, 64, 128, 256)
    directory = bytearray(struct.pack('<HHH',0,1,len(sizes)))
    data = bytearray()
    for size in sizes:
        surface = pg.Surface((size,size),pg.SRCALPHA)
        pg.draw.rect(surface, '#181934',surface.get_rect(),border_radius=size//5)
        pg.draw.rect(surface, '#ffb345',surface.get_rect(),max(1,size//30),size//5)
        # Use the head and leaf as the app icon.
        head = frame.subsurface((0,0,frame.get_width(),frame.get_width()))
        inset = max(1, size//16)
        surface.blit(pg.transform.smoothscale(head, (size-2*inset,)*2),(inset,inset))
        buff = io.BytesIO()
        pg.image.save(surface,buff,'app.png')
        blob = buff.getvalue()
        offset = 6+16*len(sizes)+len(data)
        directory.extend(struct.pack('<BBBBHHII',size%256,size%256,0,0,1,32,len(blob),offset))
        data.extend(blob)
    pg.quit()
    return directory+data


def package():
    if sys.version_info[:2] != (3,13) or platform.machine() != 'AMD64':
        raise SystemExit('Build using Windows x64 CPython 3.13.')
    WORK.mkdir(exist_ok=True)
    OUT.parent.mkdir(exist_ok=True)
    ico = WORK / 'MathMine.ico'
    ico.write_bytes(icon())
    payload = WORK / 'MathMine.zip'
    with zipfile.ZipFile(payload,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for file in ('pythonw.exe','python313.dll','python3.dll','vcruntime140.dll',
                     'vcruntime140_1.dll','LICENSE.txt'):
            z.write(PY/file,file)
        z.writestr('python313._pth','.\nLib\nDLLs\n')
        # Copy only the interpreter standard library. Never bundle local site-packages.
        for path in sorted((PY/'Lib').rglob('*.py')):
            rel = path.relative_to(PY/'Lib')
            if rel.parts[0] in ('site-packages','test','ensurepip','idlelib','tkinter',
                                'turtledemo','venv','__phello__'):
                continue
            z.write(path, path.relative_to(PY))
        for path in sorted((PY/'DLLs').iterdir()):
            if (path.suffix.lower() in ('.dll','.pyd')
                    and not path.name.startswith(('_test','_tkinter','_ctypes_test','tcl','tk86'))):
                z.write(path,path.relative_to(PY))
        for path in sorted(GAME.iterdir()):
            if path.suffix.lower() in ('.py','.pyd','.dll','.ttf','.bmp','.ico'):
                z.write(path,'pygame/'+path.name)
        z.write(GAME/'docs/generated/LGPL.txt','pygame/LGPL.txt')
        z.write(GAME.parent/('pygame-'+pg.version.ver+'.dist-info')/'METADATA','pygame/METADATA')
        for file in ('main.py','states.py','settings.py','assets/sprite_loader.py'):
            z.write(ROOT/file,file)
        for directory in ('lantern','systems','player','world','ui'):
            for path in sorted((ROOT/directory).glob('*.py')):
                z.write(path,path.relative_to(ROOT))
        for path in sorted((ROOT/'assets').rglob('*.png')):
            z.write(path,path.relative_to(ROOT))
        z.write(TOOLS/'launcher.pyw','launcher.pyw')
        z.write(ico,ico.name)
    csc = Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    subprocess.run([str(csc),'/nologo','/target:winexe','/platform:anycpu','/optimize+',
                    '/r:System.Windows.Forms.dll','/r:Microsoft.CSharp.dll',
                    '/r:System.IO.Compression.dll','/r:System.IO.Compression.FileSystem.dll',
                    r'/resource:.build\MathMine.zip,MathMine.zip',r'/win32icon:.build\MathMine.ico',
                    r'/out:releases\MathMine-Setup.exe',r'tools\windows\Setup.cs'],check=True,cwd=ROOT)
    print(OUT, OUT.stat().st_size)


if __name__ == '__main__':
    package()

