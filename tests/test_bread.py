"""A5. 빵(목록 · 페이지네이션 · 상세)."""
from .helpers import OriginalSiteTestCase, digest


def bread_cards(p):
    """목록의 빵 카드: 링크 글(제목 · 원산지 · 종류)과 href, 순서대로."""
    return [l for l in p.links_in('main') if '/breads/' in (l[1] or '') and l[1] != '/breads/']


class BreadTests(OriginalSiteTestCase):
    extras = ('breads',)

    def test_list_order_and_paging(self):
        # 라이브 25개를 first_published_at 내림차순, 12개씩 3쪽.
        out = {}
        for n in (1, 2, 3):
            r, p = self.view('/breads/?page=%d' % n)
            nav = [l for l in p.links_in('main') if (l[1] or '').startswith('?page=')]
            out[n] = {'status': r.status_code, 'cards': bread_cards(p), 'count': len(bread_cards(p)),
                      'pager_links': nav, 'pager_text': p.region('nav:Pagination')}
        self.expect(out)

    def test_bad_page_numbers(self):
        # 숫자가 아니면 1쪽, 범위를 벗어나면 마지막 쪽. 이전/다음의 활성 · 비활성 글.
        out = {}
        for q in ('abc', '99', '0', '-1', ''):
            r, p = self.view('/breads/?page=' + q)
            out[q or '(empty)'] = {'status': r.status_code, 'first': bread_cards(p)[:1], 'count': len(bread_cards(p)),
                                   'pager_text': p.region('nav:Pagination')}
        self.expect(out)

    def test_detail_fields(self):
        out = {}
        for slug in ('anpan', 'baguette-french-stick-french-bread', 'bolani'):
            r, p = self.view('/breads/%s/' % slug)
            main = p.region('main')
            out[slug] = {'status': r.status_code, 'title': p.title, 'h1': [h[1] for h in p.headings if h[0] == 'h1'],
                         'meta_headings': [h[1] for h in p.headings if h[0] == 'h4'], 'main': digest(main),
                         'tail': main[-160:]}
        self.expect(out)

    def test_unpublished_hidden(self):
        r, p = self.view('/breads/?page=3')
        r2 = self.get('/breads/hidden-loaf/')
        everywhere = ''.join(self.view('/breads/?page=%d' % n)[1].text() for n in (1, 2, 3))
        self.expect({'detail_status': r2.status_code, 'in_list': 'Hidden loaf' in everywhere})
