"""Optional browser smoke test against local dist. Requires Playwright and Chromium."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = 'https://mathnotslop.github.io/'
DIST = Path(__file__).resolve().parent / 'dist'


def local_page(route):
    # Preserve canonical links and the secure clipboard origin without going live.
    path = urlsplit(route.request.url).path.lstrip('/')
    file = DIST / path
    if file.is_dir():
        file /= 'index.html'
    if not file.is_file() or DIST not in file.resolve().parents:
        route.abort()
    else:
        route.fulfill(path=file)


def check():
    numbers = json.loads((DIST / 'note-numbers.json').read_text())
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'))
        context = browser.new_context(permissions=['clipboard-read', 'clipboard-write'])
        context.route(BASE + '**', local_page)
        page = context.new_page()
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.goto(BASE)
        cards = page.locator('[data-note]')
        def order():
            return cards.evaluate_all("nodes => nodes.map(n => n.id)")

        newest = order()
        batch = ['lehmann-gaussian-correlation-ancillary', 'jottrand-infinite-skeleton-paths',
                 'turan-maximal-rational-interpolation', 'jottrand-vanishing-segment-directions']
        assert [numbers[slug] for slug in batch] == [1422, 1421, 1420, 1419]
        assert [slug for slug in newest if slug in batch] == batch
        sort = page.locator('#catalogue-order')
        sort.select_option('significance')
        assert order() != newest
        sort.select_option('newest')
        assert order() == newest
        search = page.locator('#filter')
        card = page.locator('[data-note]:visible')
        search.fill('389')
        expect(card).to_have_count(1)
        expect(card.locator('h3 a')).to_have_attribute('href', BASE + 'notes/erdos-pach-property-I/')
        child = page.locator('[data-child-number]').first
        search.fill('Note ' + child.get_attribute('data-child-number'))
        expect(child).to_be_visible()
        expect(card).to_have_count(1)
        search.fill('[KO26, Note 42, Thm. 1]')
        expect(card).to_have_count(1)
        page.reload()
        expect(card).to_have_count(1)
        card.locator('h3 a').click()
        expect(page).to_have_url(BASE + 'notes/goel-cap-cover-equality/')
        expect(page.locator('.series-imprint')).to_contain_text('Note 42')
        expect(page.locator('h1')).to_contain_text('Equality in the sharp spherical cap-covering bound')
        page.get_by_role('link', name='How to cite').click()
        buttons = page.locator('#citation button')
        expect(buttons).to_have_count(2)
        for name, kind in [('Copy BibTeX', 'bibtex'), ('Copy LaTeX citation', 'latex')]:
            page.get_by_role('button', name=name, exact=True).click()
            expect(page.locator('[data-copy-status]')).to_have_text(name[5:] + ' copied.')
            copied = page.evaluate('navigator.clipboard.readText()')
            assert copied == page.locator('#citation-' + kind).text_content()
            if kind == 'bibtex':
                assert 'howpublished = {\\url{https://mathnotslop.github.io/overview/}}' in copied
                assert 'note ' not in copied.lower()
            else:
                assert r'\cite[Note~42]{kravatskiy2026slop}' in copied
                assert 'Alexey Kravatskiy' in copied and BASE + 'notes/goel-cap-cover-equality/' in copied
        page.set_viewport_size({'width': 375, 'height': 812})
        assert page.locator('#citation').evaluate('(el) => el.scrollWidth <= el.clientWidth + 1')
        page.evaluate('Object.defineProperty(navigator, "clipboard", {value: undefined})')
        buttons.nth(1).click()
        expect(page.locator('#citation-latex')).to_be_visible()
        assert page.evaluate('String(getSelection())') == copied
        assert not errors, errors
        browser.close()
        print(f'Passed catalogue, nested and pasted search, reload, links, both clipboard actions '
              f'and mobile fallback ({len(numbers)} numbers).')


if __name__ == '__main__':
    check()
