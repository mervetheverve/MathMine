"""One folder of saves per child, so nobody can overwrite a sibling's game."""
from dataclasses import dataclass
import json
from pathlib import Path
import shutil
from uuid import uuid4

PICTURES = ('star', 'moon', 'heart', 'leaf', 'fish', 'sun')
IMPORTED = 'first-game'
NAME_LIMIT = 10


@dataclass(frozen=True)
class Profile:
    folder: Path
    picture: str
    name: str

    @property
    def lantern(self):
        return self.folder / 'lantern.json'

    @property
    def classic(self):
        return self.folder / 'classic.json'


class Profiles:
    """Each profile is a folder with its own card and saves."""

    def __init__(self, saves='saves'):
        self.saves = Path(saves)
        self.root = self.saves / 'profiles'

    def list(self):
        """Profiles in a steady order. An unreadable card never hides the saves."""
        found = []
        folders = sorted(self.root.iterdir()) if self.root.exists() else []
        for folder in folders:
            if not folder.is_dir() or folder.name.startswith('.'):
                continue
            try:
                card = json.loads((folder / 'profile.json').read_text(encoding='utf-8'))
                picture, name = str(card['picture']), str(card['name'])
            except (OSError, ValueError, KeyError, TypeError):
                picture, name = '', 'Player'
            if picture not in PICTURES:
                picture = PICTURES[0]
            found.append(Profile(folder, picture, name))
        return sorted(found, key=lambda p: (PICTURES.index(p.picture), p.folder.name))

    def free_pictures(self):
        used = {p.picture for p in self.list()}
        return [p for p in PICTURES if p not in used]

    def create(self, picture, name='', uid=None, copy=()):
        """Make a profile. It appears only once every file is in place."""
        uid = uid or uuid4().hex[:12]
        draft = self.root / f'.{uid}'
        shutil.rmtree(draft, ignore_errors=True)
        draft.mkdir(parents=True)
        (draft / 'profile.json').write_text(
            json.dumps({'picture': picture, 'name': name.strip()[:NAME_LIMIT]}),
            encoding='utf-8')
        for source, target in copy:
            shutil.copyfile(source, draft / target)
        folder = self.root / uid
        draft.rename(folder)
        return Profile(folder, picture, name.strip()[:NAME_LIMIT])

    def import_old_saves(self):
        """Copy the shared saves from before profiles into one, once only."""
        old = [(self.saves / a, b) for a, b in (('save.json', 'classic.json'),
                                               ('lantern.json', 'lantern.json'))
               if (self.saves / a).exists()]
        if old and not (self.root / IMPORTED).exists():
            self.create(PICTURES[0], 'First game', IMPORTED, old)
