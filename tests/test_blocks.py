"""A4. 본문 StreamField 블록."""
from bakerydemo.base.models import StandardPage
from .helpers import OriginalSiteTestCase, digest


class BlockTests(OriginalSiteTestCase):
    extras = ('blocks',)

    def _showcase(self):
        return self.view('/block-showcase/')

    def test_heading_sizes(self):
        r, p = self._showcase()
        self.expect([[h[0], h[1]] for h in p.headings if h[1] in ('Big heading', 'Middle heading', 'Small heading')])

    def test_paragraph_links(self):
        r, p = self._showcase()
        about = StandardPage.objects.get(slug='about')
        main = p.region('main')
        self.expect({
            'text': main[main.index('Some'):main.index('Some') + 140],
            'about_link_ok': ['a link to About', about.url] in p.links_in('main'),
            'document_link': [l for l in p.links_in('main') if l[0] == 'the price list'],
        })

    def test_image_caption(self):
        r, p = self._showcase()
        main = p.region('main')
        self.expect({'caption': 'A caption under the picture' in main, 'attribution': 'Photo by Someone' in main,
                     'around': main[main.index('A caption') - 20:main.index('A caption') + 70]})

    def test_block_quote(self):
        r, p = self._showcase()
        main = p.region('main')
        i = main.index('Bread is life.')
        self.expect({'quote': main[i - 10:i + 60]})

    def test_fixture_json_renders(self):
        # 예제 데이터의 블록(문단 · 제목 · 이미지 · 인용)이 오류 없이 읽히고 글이 같다.
        out = {}
        for url in ('/blog/wild-yeast/', '/blog/bread-circuses/', '/locations/reykjavik/', '/about/', '/contact-us/'):
            r, p = self.view(url)
            out[url] = [r.status_code, digest(p.region('main'))]
        self.expect(out)
