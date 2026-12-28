"""Regression tests for note-page citation rendering (run: python -m unittest test_note_citations)."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

HERE = Path(__file__).resolve().parent
BIB = '''@article{ks, author={Kulli, V. R. and Sigarkanti, S. C.},
 title={Inverse domination in graphs}, year={1991},
 url={https://example.com/kulli}}
@article{ddm, author={Domke, Gayla S. and Dunbar, Jean E. and Markus, Lisa R.},
 title={The inverse domination number of a graph}, year={2004},
 doi={10.1234/example}}
'''
KEY = 'kravatskiy2026slop'
COLLECTION = '''@misc{kravatskiy2026slop,
 author={Kravatskiy, Alexey and Oseledets, Ivan}, title={{SLOP}}, year={2026},
 howpublished={\\url{https://mathnotslop.github.io/}}}
'''
UMBRELLA = ('# Citation\n\nPart of SLOP: AI-Led Research on Small and Large Open '
            'Problems in Mathematics at Scale [@kravatskiy2026slop].\n')

class Page(HTMLParser):
    def __init__(self, content):
        super().__init__(); self.ids=[]; self.hrefs=[]; self.feed(content)
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if 'id' in attrs: self.ids.append(attrs['id'])
        if 'href' in attrs: self.hrefs.append(attrs['href'])

class NoteCitationsTest(unittest.TestCase):
    def test_static_build(self):
        with tempfile.TemporaryDirectory() as d:
            work = Path(d)
            generator = work/'generator'; generator.mkdir()
            for name in ('build.py', 'citations.py', 'citation.js', 'catalogue.js', 'style.css'):
                shutil.copyfile(HERE/name, generator/name)
            source = work/'source'; source.mkdir()
            output = work/'output'
            slugs = ['kulli', 'manual', 'missing', 'umbrella-only', 'malformed', 'ordinary']
            (generator/'catalogue.json').write_text(json.dumps({'ratings':{s:3 for s in slugs}}))
            math_example = r' $\exp(-I_q(t))$, $\Gamma=1+m^{-1}(1+O(m^{-1/2}))$, $\ge cE^{3d}q(cE)$. '
            (source/'README.md').write_text('# Test\n\n### Combinatorics\n\n'+'\n'.join(
                f'| Question | {"Banach *-algebra and Hilbert *-representation" + math_example if s == "ordinary" else "Answer"} | {"Banach *-algebra, not a C*-algebra" if s == "ordinary" else "Scope"} | [Proof](results/combinatorics/{s}/) |' for s in slugs))
            (source/'note-numbers.json').write_text(json.dumps({'numbers':{s:i+1 for i,s in enumerate(slugs)}, 'through':'0'*40}))
            (source/'CITATIONS.bib').write_text(COLLECTION)
            cases = {
                'kulli': ('# Main title\n\nSee [@ddm, p. 150].\n',
                          '# Proof\n\n## Abstract\n\nSee [@ks].\n\n## Argument\n\n'
                          'Domke et al. [@ddm Conjecture 1, p. 150]. On a formula $x^2$.\n\n'+UMBRELLA, BIB),
                'manual': ('# Manual\n\nSee [@ddm].\n\n# References\n\nDomke et al., 2004.\n', None, BIB),
                'missing': ('# Missing\n\nSee [@unknown, p. 3] and [@kravatskiy2026slop].\n\n'
                            '# Citation\n\nKeep this special guidance.\n', None, None),
                'umbrella-only': ('# Umbrella only\n\n'+UMBRELLA, None, None),
                'malformed': ('# Malformed\n\nSee [@abc].\n', None, '@foo{abc, broken{'),
                'ordinary': ('# Plain markdown\n\n**Bold** and $x^2$ and `[@literal]`.\n\nResearch led by OpenAI Dot; independently reviewed. [PDF](note.pdf) · [Proof](proof.md) · [LaTeX source](note.tex) · [Bibliography](refs.bib).\n', None, None),
            }
            for slug,(readme,proof,bib) in cases.items():
                p=source/'results/combinatorics'/slug; p.mkdir(parents=True)
                (p/'README.md').write_text(readme)
                # The builder copies and checks the PDF signature; contents are not read by this test.
                (p/'note.pdf').write_bytes(b'%PDF-1.4\n')
                if proof is not None: (p/'proof.md').write_text(proof)
                if bib is not None: (p/'refs.bib').write_text(bib)
            result=subprocess.run([sys.executable,str(generator/'build.py'),'--source',str(source),
                                   '--output',str(output),'--source-sha','0'*40,'--math-not-slop'],
                                  capture_output=True,text=True,check=True)
            self.assertIn('6 published packages',result.stdout)
            self.assertIn("Unresolved citation 'unknown'",result.stderr)
            self.assertIn('Citation bibliography parse failed',result.stderr)
            def content(slug): return (output/'notes'/slug/'index.html').read_text()
            for slug in slugs:
                html=content(slug); p=Page(html)
                self.assertEqual(len(p.ids),len(set(p.ids)),slug)
                for ref in p.hrefs:
                    if ref.startswith('#'): self.assertIn(ref[1:],p.ids,(slug,ref))
                self.assertEqual(p.ids.count('citation'),1)
                self.assertEqual(p.ids.count('citation-bibtex'),1)
                self.assertEqual(p.ids.count('citation-latex'),1)
                self.assertIn('data-copy="citation-bibtex"',html)
                self.assertIn('data-copy="citation-latex"',html)
                if slug!='ordinary': self.assertNotIn('[@',html)
            kulli=content('kulli'); p=Page(kulli)
            self.assertEqual(p.hrefs.count('#note-ref-ddm'),2)
            self.assertEqual(p.hrefs.count('#note-ref-ks'),1)
            self.assertEqual(p.ids.count('note-ref-ddm'),1)
            self.assertIn('Conjecture 1, p. 150',kulli.replace('\u00a0',' '))
            self.assertIn('https://doi.org/10.1234/example',p.hrefs)
            self.assertIn('https://example.com/kulli',p.hrefs)
            self.assertIn('<math',kulli)
            self.assertIn('\\cite[Note~1]{kravatskiy2026slop}',kulli)
            self.assertIn('\\href{https://mathnotslop.github.io/notes/kulli/}{\\emph{Main title}}',kulli)
            self.assertNotIn('proof-citation',p.ids)
            manual=content('manual'); p=Page(manual)
            self.assertIn('https://doi.org/10.1234/example',p.hrefs)
            self.assertIn('package-references',p.ids)
            self.assertNotIn('note-references',p.ids)
            missing=content('missing'); self.assertIn('Missing Bibliography Entry',missing)
            self.assertIn('Keep this special guidance',missing)
            self.assertIn('https://mathnotslop.github.io/',Page(missing).hrefs)
            self.assertNotIn('note-ref-kravatskiy2026slop',Page(missing).ids)
            self.assertNotIn('note-references',Page(content('umbrella-only')).ids)
            self.assertIn('Missing Bibliography Entry',content('malformed'))
            ordinary=content('ordinary')
            self.assertIn('<strong>Bold</strong>',ordinary)
            self.assertIn('<math',ordinary)
            self.assertIn('<code>[@literal]</code>',ordinary)
            self.assertIn('<p class="byline">Research led by OpenAI Dot; independently reviewed</p>',ordinary)
            self.assertNotIn('[PDF](note.pdf)',ordinary)
            self.assertIn('>PDF</a>',ordinary)
            home=(output/'index.html').read_text()
            self.assertIn('LaTeX citation example',home)
            self.assertIn(r'\cite[Note~1]{kravatskiy2026slop}',home)
            self.assertIn(r'\href{https://mathnotslop.github.io/notes/kulli/}{\emph{Main title}}',home)
            self.assertIn('For the collection as a whole',home)
            self.assertIn('Banach *-algebra and Hilbert *-representation',home)
            self.assertIn('Banach *-algebra, not a C*-algebra',home)
            self.assertNotIn('<em>-algebra and Hilbert </em>',home)
            self.assertIn(r'\exp(-I_q(t))</annotation>',home)
            self.assertIn(r'\Gamma=1+m^{-1}(1+O(m^{-1/2}))</annotation>',home)
            self.assertIn(r'\ge cE^{3d}q(cE)</annotation>',home)
            self.assertIn('<msub><mi>I</mi><mi>q</mi></msub>',home)
            self.assertNotIn('m<sup>(−1)(1+O(m</sup>',home)

if __name__ == '__main__': unittest.main()
