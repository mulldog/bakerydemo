"""A2. 홈(`/`)."""
from .helpers import OriginalSiteTestCase, digest


class HomeTests(OriginalSiteTestCase):

    def test_hero_and_cta(self):
        r, p = self.view('/')
        main = p.region('main')
        self.expect({
            'status': r.status_code, 'title': p.title,
            'h1': [h[1] for h in p.headings if h[0] == 'h1'],
            'main_start': main[:200],
            'cta_link': [l for l in p.links_in('main') if l[0] == 'Learn more about Wagtail'],
        })

    def test_body_stream(self):
        r, p = self.view('/')
        self.expect(digest(p.region('main')), 'main')
        self.expect([h for h in p.headings if h[0] in ('h2', 'h3')], 'headings')

    def test_promo_area(self):
        r, p = self.view('/')
        main = p.region('main')
        i = main.index('Our most excellent bread')
        self.expect({'promo': main[i:i + 260]})

    def test_featured_sections(self):
        # 템플릿은 섹션 1에서 slice:"4"(keep.md 는 3개), 섹션 2는 3개, 섹션 3은 6개를 자른다.
        # [원본 버그 표시] keep.md 의 「섹션 1은 최대 3개」와 달리 원본은 4개를 낸다. 지금 동작(4개)을 지킨다.
        r, p = self.view('/')
        links = p.links_in('main')
        titles = [h[1] for h in p.headings if h[0] == 'h2']
        self.expect({'section_titles': titles, 'links': links})
