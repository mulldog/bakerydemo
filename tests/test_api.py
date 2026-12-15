"""B. 외부 연동 API(/api/v2/). 새 판에서 필드가 늘어나는 것은 허용하되, 기존 필드가 사라지거나 값이 바뀌면 깨진다.

기대값은 원본이 낸 JSON 이다. 비교는 `subset()` 으로 한다: 기대값에 있는 키와 값이 실제 응답에도 그대로 있어야 한다.
"""
import json

from .helpers import OriginalSiteTestCase


def subset(expected, actual):
    """기대값의 모든 키 · 값이 actual 에 있으면 [] , 아니면 다른 곳의 경로 목록."""
    bad = []

    def walk(e, a, path):
        if isinstance(e, dict):
            if not isinstance(a, dict):
                bad.append(path)
                return
            for k, v in e.items():
                if k not in a:
                    bad.append(path + '/' + k + ' (없어짐)')
                else:
                    walk(v, a[k], path + '/' + k)
        elif isinstance(e, list):
            if not isinstance(a, list) or len(e) != len(a):
                bad.append(path + ' (목록 길이/타입)')
                return
            for i, (x, y) in enumerate(zip(e, a)):
                walk(x, y, '%s[%d]' % (path, i))
        elif e != a:
            bad.append('%s: %r != %r' % (path, e, a))

    walk(expected, actual, '')
    return bad


class ApiBase(OriginalSiteTestCase):
    def api(self, url, status=200):
        r = self.get(url)
        self.assertEqual(r.status_code, status, url)
        return r, json.loads(r.content.decode('utf-8'))

    def api_all(self, url):
        """한 번에 20개까지(WAGTAILAPI_LIMIT_MAX 기본값)라서 offset 으로 이어 받는다."""
        sep = '&' if '?' in url else '?'
        items, offset, first = [], 0, None
        while True:
            r, d = self.api('%s%slimit=20&offset=%d' % (url, sep, offset))
            first = first or d
            items += d['items']
            offset += 20
            if offset >= d['meta']['total_count']:
                return first['meta']['total_count'], items

    def expect_api(self, actual, label=''):
        """API 응답용 비교: 필드가 늘어나는 것은 허용한다."""
        feature = self._feature()
        key = self._testMethodName + ('/' + label if label else '')
        table = self._load_expected(feature)
        self.assertIsNotNone(table, '기대값 파일이 없다')
        self.assertIn(key, table, '기대값이 없다: %s' % key)
        actual = json.loads(json.dumps(actual, ensure_ascii=False, default=str))
        self.assertEqual([], subset(table[key], actual), '원본이 낸 값과 다르다: ' + key)


def item_brief(it):
    m = it['meta']
    return {'id': it['id'], 'type': m['type'], 'slug': m['slug'], 'title': it['title'],
            'detail_url': m['detail_url'], 'html_url': m['html_url'], 'first_published_at': m['first_published_at']}


class PagesApiTests(ApiBase):

    def test_pages_list_shape(self):
        r, d = self.api('/api/v2/pages/')
        total, items = self.api_all('/api/v2/pages/')
        self.expect_api({'content_type': r['Content-Type'], 'total_count': total,
                         'top_keys': sorted(d.keys()), 'item_keys': sorted(d['items'][0].keys()),
                         'meta_keys': sorted(d['items'][0]['meta'].keys()),
                         'items': [item_brief(i) for i in items]})

    def test_pages_live_count(self):
        r, d = self.api('/api/v2/pages/')
        total, items = self.api_all('/api/v2/pages/')
        r2 = self.get('/api/v2/pages/?limit=21')
        self.expect_api({'default_total': d['meta']['total_count'], 'default_returned': len(d['items']),
                         'all_returned': len(items), 'limit21_status': r2.status_code,
                         'limit21_body': json.loads(r2.content.decode('utf-8'))})

    def test_pages_type_filter(self):
        out = {}
        for t in ('blog.BlogPage', 'breads.BreadPage', 'locations.LocationPage', 'base.StandardPage',
                  'base.HomePage', 'base.GalleryPage', 'base.FormPage', 'blog.BlogIndexPage'):
            total, items = self.api_all('/api/v2/pages/?type=' + t)
            out[t] = {'total': total, 'titles': [i['title'] for i in items]}
        self.expect_api(out)

    def test_pages_fields_and_body_json(self):
        # [원본 동작] 어떤 모델도 api_fields 를 정의하지 않아서, 모델 필드(body · introduction …)는 API 로 나오지 않는다.
        # keep.md 의 「StreamField body JSON 이 그대로」는 지금 API 에 노출이 없다는 뜻이다. 400 과 오류 글, 그리고
        # 기본으로 나오는 필드(html_url, parent, seo 등)를 그대로 지킨다.
        out = {}
        for t, fields in (('blog.BlogPage', 'subtitle,introduction,body,date_published,tags'),
                          ('breads.BreadPage', 'introduction,body,origin,bread_type'),
                          ('locations.LocationPage', 'address,lat_long'),
                          ('base.StandardPage', 'introduction,body'),
                          ('blog.BlogPage', 'seo_title,search_description,parent'),
                          ('blog.BlogPage', '*'),
                          ('blog.BlogPage', '_,title,slug')):
            r = self.get('/api/v2/pages/?limit=2&type=%s&fields=%s' % (t, fields))
            out['%s?fields=%s' % (t, fields)] = {'status': r.status_code, 'body': json.loads(r.content.decode('utf-8'))}
        self.expect_api(out)

    def test_pages_query_params(self):
        out = {}
        for name, q in (('limit', 'limit=2'), ('offset', 'limit=3&offset=4'), ('order_title', 'limit=20&order=title'),
                        ('order_neg_id', 'limit=5&order=-id'), ('order_random_rejected', ''),
                        ('search', 'search=bread&limit=20'), ('child_of', 'child_of=61'),
                        ('descendant_of', 'descendant_of=63&limit=20'), ('slug', 'slug=about'),
                        ('locale', 'locale=en&limit=3')):
            if not q:
                continue
            r, d = self.api('/api/v2/pages/?' + q)
            out[name] = {'total': d['meta']['total_count'], 'items': [[i['id'], i['title']] for i in d['items']]}
        self.expect_api(out)

    def test_page_detail(self):
        out = {}
        for pid in (62, 64, 34, 76, 69):
            r, d = self.api('/api/v2/pages/%d/' % pid)
            out[str(pid)] = d
        self.expect_api(out)

    def test_pages_errors(self):
        out = {}
        for name, url in (('no_such_id', '/api/v2/pages/99999/'), ('bad_field', '/api/v2/pages/?fields=nonsense'),
                          ('bad_filter', '/api/v2/pages/?nonsense=1'), ('bad_type', '/api/v2/pages/?type=x.Y'),
                          ('bad_limit', '/api/v2/pages/?limit=abc'), ('bad_order', '/api/v2/pages/?order=nonsense')):
            r = self.get(url)
            out[name] = {'status': r.status_code, 'body': json.loads(r.content.decode('utf-8'))}
        self.expect_api(out)

    def test_pages_find(self):
        out = {}
        for name, url in (('found', '/api/v2/pages/find/?html_path=/about/'), ('missing', '/api/v2/pages/find/?html_path=/nope/')):
            r = self.get(url)
            out[name] = {'status': r.status_code, 'location': r.get('Location'), 'body': r.content.decode('utf-8')[:200]}
        self.expect_api(out)


class ImagesDocumentsApiTests(ApiBase):
    extras = ('document',)

    def test_images_list_and_detail(self):
        r, d = self.api('/api/v2/images/?limit=3')
        r2, d2 = self.api('/api/v2/images/%d/' % d['items'][0]['id'])
        total, items = self.api_all('/api/v2/images/')
        self.expect_api({'total': d['meta']['total_count'], 'list': d, 'detail': d2, 'all_titles': [i['title'] for i in items]})

    def test_image_rendition_urls(self):
        r, d = self.api('/api/v2/images/?limit=3')
        det = self.api('/api/v2/images/%d/' % d['items'][0]['id'])[1]
        import re
        self.expect_api({'download_url_shape': re.sub(r'\d+', 'N', det['meta']['download_url'])})

    def test_documents_list_and_detail(self):
        r, d = self.api('/api/v2/documents/')
        r2, d2 = self.api('/api/v2/documents/%d/' % d['items'][0]['id'])
        import re
        shape = lambda x: re.sub(r'\d+', 'N', x)
        self.expect_api({'total': d['meta']['total_count'], 'keys': sorted(d['items'][0].keys()),
                         'item': {'title': d['items'][0]['title'], 'type': d['items'][0]['meta']['type'],
                                  'detail_url': shape(d['items'][0]['meta']['detail_url']),
                                  'download_url': shape(d['items'][0]['meta']['download_url'])},
                         'detail_keys': sorted(d2.keys())})


class ApiCommonTests(ApiBase):

    def test_content_type_json(self):
        out = {}
        for url in ('/api/v2/pages/', '/api/v2/images/', '/api/v2/documents/', '/api/v2/pages/62/'):
            out[url] = self.get(url)['Content-Type']
        self.expect_api(out)

    def test_readonly_without_auth(self):
        out = {'get_anonymous': self.get('/api/v2/pages/').status_code}
        for method in ('post', 'put', 'delete', 'patch'):
            out[method] = getattr(self.client, method)('/api/v2/pages/').status_code
        self.expect_api(out)

    def test_urls_host_and_path(self):
        r, d = self.api('/api/v2/pages/62/')
        r2, d2 = self.api('/api/v2/images/?limit=1')
        self.expect_api({'page_detail_url': d['meta']['detail_url'], 'page_html_url': d['meta']['html_url'],
                         'image_detail_url': d2['items'][0]['meta']['detail_url'],
                         'image_download_url_prefix': d2['items'][0]['meta']['download_url'].rsplit('/', 1)[0]})
