"""Save system - JSON files that survive crashes, bad disks and typos."""
import json
import os
import shutil
import time


def replace(source, target):
    """os.replace, retried because OneDrive and antivirus briefly lock files."""
    for attempt in range(5):
        try:
            return os.replace(source, target)
        except PermissionError:
            if attempt == 4:
                raise
            time.sleep(.05)


class SaveManager:
    """Reads and writes one save file, keeping the last good copy beside it."""

    def __init__(self, save_path='saves/save.json'):
        self.save_path = save_path
        self.notice = ''  # problem to show the player, if any

    @property
    def backup_path(self):
        return f'{self.save_path}.bak'

    def save(self, game_state):
        """Swap in a complete new file. Returns False, with a notice, on failure."""
        path = str(self.save_path)
        temp = path + '.tmp'
        try:
            text = json.dumps(game_state, indent=2)
            os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
            with open(temp, 'w', encoding='utf-8') as f:
                f.write(text)
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(path):
                shutil.copyfile(path, self.backup_path + '.tmp')
                replace(self.backup_path + '.tmp', self.backup_path)
            replace(temp, path)
        except (OSError, TypeError, ValueError) as e:
            print(f'Save failed: {e}')
            self.notice = 'Your game could not be saved. Ask a grown-up to check the disk.'
            return False
        self.notice = ''
        return True

    def load(self, parse=lambda data: data):
        """Return parse(saved data), falling back to the last good copy.

        Returns None if nothing usable exists. A damaged file is never deleted.
        """
        path = str(self.save_path)
        self.notice = ''
        for source in (path, self.backup_path):
            if not os.path.exists(source):
                continue
            try:
                with open(source, encoding='utf-8') as f:
                    result = parse(json.load(f))
            except (OSError, ValueError, TypeError, KeyError,
                    AttributeError, IndexError) as e:
                print(f'Load failed for {source}: {e!r}')
                self.notice = 'This save is damaged and could not be opened.'
                continue
            if source != path and os.path.exists(path):
                try:  # keep it for a grown-up, and out of the next backup
                    replace(path, path + '.damaged')
                except OSError as e:
                    print(f'Could not set aside {path}: {e}')
                self.notice = 'The last save was damaged. This is the one before it.'
            return result
        return None

    def has_save(self):
        """Check if a save file exists."""
        return os.path.exists(self.save_path) or os.path.exists(self.backup_path)

    def archive(self):
        """Set existing saves aside before starting over."""
        stamp = time.strftime('%Y%m%d-%H%M%S')
        for path in (str(self.save_path), self.backup_path):
            if os.path.exists(path):
                replace(path, f'{path}.{stamp}.old')
