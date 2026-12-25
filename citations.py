"""Stable SLOP locators and collection-level citations."""
import json
import re
import subprocess


def note_numbers(source, sha, aliases):
    registry = json.loads((source / 'note-numbers.json').read_text(encoding='utf-8'))
    numbers = registry['numbers']
    anchor = registry['through']
    if (not re.fullmatch('[0-9a-f]{40}', anchor)
            or any(type(n) is not int for n in numbers.values())
            or sorted(numbers.values()) != list(range(1, len(numbers) + 1))):
        raise ValueError('Invalid SLOP number registry')

    def assign(slug):
        slug = aliases.get(slug, slug)
        if slug not in resolved:
            resolved[slug] = len(resolved) + 1

    resolved = {}
    for slug, number in numbers.items():
        target = aliases.get(slug, slug)
        if target in resolved:
            raise ValueError(f'Cannot merge two numbered notes into {target}')
        resolved[target] = number

    if (source / '.git').exists():
        def git(*args):
            return subprocess.check_output(['git', '-C', str(source), *args], text=True)
        if anchor not in git('rev-list', '--first-parent', sha).splitlines():
            raise ValueError('Need full main history including the number registry snapshot')
        # Retain even short-lived listings. Sort using the names at publication,
        # before applying redirects, so later renames cannot reorder a batch.
        changes = git('log', '--first-parent', '--reverse', '--format=@@@%H',
                      '-U0', anchor + '..' + sha, '--', 'README.md')
        for patch in changes.split('@@@'):
            batch = set()
            for line in patch.splitlines():
                if line.startswith(('+|', '+- ')):
                    match = re.search(r'\]\((?:https://github\.com/alexlegeartis/(?:MathNotSlop|OpenSmallProblems)/(?:tree|blob)/[^/]+/)?results/[a-z0-9-]+/([A-Za-z0-9-]+)/?\)', line)
                    if match:
                        batch.add(match.group(1))
            for slug in sorted(batch):
                assign(slug)
    return resolved


def arxiv_edition(source, sha, entries, numbers):
    """Only explicitly listed notes with identical Git package contents qualify."""
    path = source / 'overview' / 'arxiv.json'
    if not path.exists():
        return None, {}
    edition = json.loads(path.read_text(encoding='utf-8'))
    if not re.fullmatch(r'\d{4}\.\d{5}', edition['id']) or not edition['versions']:
        raise ValueError('Invalid arXiv edition')
    return edition['id'], inclusion_versions(source, sha, entries, numbers, edition['versions'])


def inclusion_versions(source, sha, entries, numbers, versions):
    def package_trees(commit):
        # A move between sections does not change the Git tree of the note.
        rows = subprocess.check_output(
            ['git', '-C', str(source), 'ls-tree', '-dr', commit, '--', 'results'], text=True)
        trees = {}
        for line in rows.splitlines():
            metadata, folder = line.split('\t', 1)
            if folder.count('/') == 2:
                trees[folder.split('/')[-1]] = metadata.split()[2]
        return trees

    current = package_trees(sha)
    included = {}
    for version, item in enumerate(versions, 1):
        commit = item['commit']
        listed = set(item['notes'])
        if not re.fullmatch('[0-9a-f]{40}', commit) or not listed <= set(numbers.values()):
            raise ValueError('Invalid arXiv contents')
        archived = package_trees(commit)
        for entry in entries:
            slug = entry['path'].split('/')[-1]
            number = numbers[slug]
            if number in listed and slug in archived and archived[slug] == current.get(slug):
                included[number] = version
    return included


def latex_citation(author, title, url, number, key):
    # Pandoc preserves math, but leaves a few Unicode symbols unknown to pdfLaTeX.
    title = title.translate(str.maketrans({
        'ℓ': r'\ensuremath{\ell}', 'σ': r'\ensuremath{\sigma}', '∞': r'\ensuremath{\infty}',
        '₀': r'\textsubscript{0}', 'ᵖ': r'\textsuperscript{p}', '⁻': r'\textsuperscript{-}',
        '¹': r'\textsuperscript{1}', '²': r'\textsuperscript{2}', 'ș': r'\c{s}', 'ț': r'\c{t}',
    }))
    author = re.sub(r'([&%$#_{}])', r'\\\1', author)
    return (rf'{author}, \href{{{url}}}{{\emph{{{title}}}}}~'
            rf'\cite[Note~{number}]{{{key}}}')
