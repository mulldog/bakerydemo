"""A10. 검색."""
from .compat import Query
from .helpers import OriginalSiteTestCase, Page


def results(p):
    """결과 줄: `Blog post: <제목>` 같은 글과 링크."""
    return [l for l in p.links_in('main') if (l[1] or '').startswith('/') and l[1] != '/']


class SearchTests(OriginalSiteTestCase):
    extras = ('breads', 'unpublished')

    def test_no_query(self):
        r, p = self.view('/search/')
        r2, p2 = self.view('/search/?q=')
        self.expect({'no_q': p.region('main'), 'empty_q': p2.region('main'), 'status': r.status_code})

    def test_no_results(self):
        r, p = self.view('/search/?q=zzzxqj')
        self.expect({'status': r.status_code, 'main': p.region('main')})

    def test_only_blog_bread_location_live(self):
        out = {}
        for q in ('bread', 'wagtail', 'Reykjavik', 'Laugavegur', 'Skagabraut', 'Secret', 'Welcome', 'Contact', 'Hidden', 'Draft', 'Gallery'):
            r, p = self.view('/search/?q=' + q)
            out[q] = [l for l in results(p)]
        self.expect(out)

    def test_result_prefixes(self):
        r, p = self.view('/search/?q=baking')
        main = p.region('main')
        self.expect({'main': main, 'links': results(p)})

    def test_paging_and_bad_page(self):
        # 결과 10개씩. 25개 이상이 나오는 단어로 1~3쪽과 잘못된 쪽 번호. 숫자 링크는 `?page=` 형식 그대로 기록.
        out = {}
        for n in ('1', '2', '3', 'abc', '99'):
            r, p = self.view('/search/?q=loaf&page=' + n)
            out[n] = {'status': r.status_code, 'count': len(results(p)), 'first': results(p)[:1], 'last': results(p)[-1:]}
        r, p = self.view('/search/?q=loaf')
        out['pager'] = {'has_pager_links': [l for l in p.links_in('main') if (l[1] or '').startswith('?page')]}
        # [원본 동작] 검색 결과 화면에는 쪽 이동 링크가 없다(has_pager_links 가 빈 목록).
        # [원본 버그 표시] 헤더 검색 폼은 /search (슬래시 없음) 로 보내고, search_box.html 의 입력 이름은 query 라서
        # 그 입력으로는 검색이 안 된다. 헤더 폼의 현재 값을 기록한다.
        out['header_form'] = [f for f in p.forms if f['method'] == 'get']
        self.expect(out)

    def test_records_query_hit(self):
        # [원본 동작] 같은 검색어는 Query 한 줄에 히트가 쌓이고, 일별 히트가 따로 오른다.
        before = Query.objects.count()
        self.get('/search/?q=bread')
        self.get('/search/?q=bread')
        self.get('/search/?q=croissant')
        q = Query.objects.get(query_string='bread')
        self.expect({'new_queries': Query.objects.count() - before, 'bread_hits': q.hits,
                     'bread_daily': q.daily_hits.count(),
                     'croissant_hits': Query.objects.get(query_string='croissant').hits})

    def test_html_escaped(self):
        r, p = self.view('/search/?q=%3Cscript%3Ealert(1)%3C%2Fscript%3E')
        html = r.content.decode('utf-8')
        self.expect({'status': r.status_code, 'main': p.region('main'), 'raw_tag_in_html': '<script>alert(1)' in html})
