"""Run python3 -m unittest test_citations in the site repository."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from citations import note_numbers, latex_citation, arxiv_edition, inclusion_versions


class CitationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git('init', '-q', '-b', 'main')
        self.anchor = self.publish('first')
        seed = {'through': self.anchor, 'numbers': {'first': 1}}
        (self.root / 'note-numbers.json').write_text(json.dumps(seed))

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), '-c', 'user.name=Test',
            '-c', 'user.email=test@example.org', *args], text=True).strip()

    def publish(self, *names):
        for name in names:
            folder = self.root / 'results' / 'math' / name
            folder.mkdir(parents=True, exist_ok=True)
            (folder / 'README.md').write_text(name)
        readme = ''.join(f'| Q | A | S | [Note](results/math/{s}/) |\n' for s in names)
        (self.root / 'README.md').write_text(readme + '- [External](https://example.org/)\n')
        self.git('add', '.')
        self.git('commit', '-qm', 'Update catalogue')
        return self.git('rev-parse', 'HEAD')

    def test_replay(self):
        self.publish('z', 'first', 'a')
        self.publish('a', 'z', 'first')
        saved = {'first': 1, 'a': 2, 'z': 3}
        for _ in range(3):
            self.assertEqual(note_numbers(self.root, 'HEAD', {}), saved)
        self.publish('z', 'first')
        self.publish('first', 'I', 'earlier')
        self.assertEqual(note_numbers(self.root, 'HEAD', {'z': 'earlier'}),
                         {'first': 1, 'a': 2, 'earlier': 3, 'I': 4})

    def test_versions(self):
        head = self.publish('first', 'second')
        entries = [{'path': 'results/math/first'}, {'path': 'results/math/second'}]
        numbers = {'first': 1, 'second': 2}
        self.assertEqual(arxiv_edition(self.root, head, entries, numbers), (None, {}))
        versions = [{'commit': self.anchor, 'notes': [1]}]
        self.assertEqual(inclusion_versions(self.root, head, entries, numbers, versions), {1: 1})
        (self.root / 'results/math/first/README.md').write_text('revised')
        self.git('commit', '-qam', 'Revision')
        self.assertEqual(inclusion_versions(self.root, 'HEAD', entries, numbers, versions), {})
        versions.append({'commit': head, 'notes': [2]})
        self.assertEqual(inclusion_versions(self.root, 'HEAD', entries, numbers, versions), {2: 2})

    def test_latex(self):
        url = 'https://mathnotslop.github.io/notes/goel-cap-cover-equality/'
        title = 'Equality in the sharp spherical cap-covering bound'
        self.assertEqual(latex_citation('A & B', title, url, 42, 'kravatskiy2026slop'),
                         r'A \& B, \href{' + url + r'}{\emph{' + title +
                         r'}}~\cite[Note~42]{kravatskiy2026slop}')


if __name__ == '__main__':
    unittest.main()
