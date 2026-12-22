import ast
from pathlib import Path
import unittest
from unittest.mock import Mock

def definitions(*names, **environment):
    # Load actual production definitions without starting the desktop UI.
    path = Path(__file__).with_name('main.py')
    tree = ast.parse(path.read_text(encoding='utf-8'))
    selected = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    if len(selected) != len(names):
        raise AssertionError('A production definition is missing')
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), environment)
    return environment

import random, sys, tempfile
class ScreensaverTests(unittest.TestCase):
    def test_only_supported_files(self):
        with tempfile.TemporaryDirectory() as temp:
            directory=Path(temp)
            for name in ('a.JPG','b.png','c.txt'):
                (directory/name).touch()
            (directory/'folder.png').mkdir()
            # Read the actual extension configuration instead of duplicating it.
            tree=ast.parse(Path(__file__).with_name('main.py').read_text(encoding='utf-8'))
            node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='IMAGE_EXTENSIONS' for t in n.targets))
            env=definitions('load_images',PICTURES_DIR=directory,IMAGE_EXTENSIONS=ast.literal_eval(node.value),random=random,sys=sys)
            self.assertEqual({p.name for p in env['load_images']()}, {'a.JPG','b.png'})
    def test_idle_and_active_monitors(self):
        idle=Mock(last_active_time=0,screensaver_active=False)
        active=Mock(last_active_time=0,screensaver_active=True)
        idle.screen_geometry.contains.return_value=False
        active.screen_geometry.contains.return_value=True
        env=definitions('MonitorManager',QTimer=Mock(),QCursor=Mock(),time=Mock(time=Mock(return_value=100)),IDLE_SECONDS=60)
        manager=env['MonitorManager'](Mock(),[idle,active])
        manager.check_monitors()
        idle.show_screensaver.assert_called_once()
        active.hide_screensaver.assert_called_once()
        self.assertEqual(active.last_active_time,100)
