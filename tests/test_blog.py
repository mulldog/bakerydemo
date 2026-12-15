"""A6. 블로그(목록 · 태그 아카이브 · 상세 · 미리보기)."""
from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages

from bakerydemo.blog.models import BlogIndexPage
from .helpers import OriginalSiteTestCase, digest

import json


def cards(p):
    return [l for l in p.links_in('main') if (l[1] or '').startswith('/blog/') and '/tags/' not in l[1] and l[1] != '/blog/']


def tag_links(p):
    return [l for l in p.links_in('main') if '/tags/' in (l[1] or '')]


class BlogTests(OriginalSiteTestCase):
    extras = ('unpublished',)

    def test_list_order(self):
        r, p = self.view('/blog/')
        self.expect({'status': r.status_code, 'cards': cards(p)})

    def test_tag_list_sorted_unique(self):
        r, p = self.view('/blog/')
        self.expect(tag_links(p))

    def test_tag_archive_filters(self):
        # [원본 동작] 글 상세의 태그 링크는 끝 슬래시가 없는 `/blog/tags/<slug>` 라서 먼저 301 로 `/…/` 에 간 뒤 목록이 나온다.
        out = {}
        tags = [l[1] for l in tag_links(self.view('/blog/')[1])]
        for url in tags:
            first = self.get(url)
            r, p = self.view(url, follow=True)
            main = p.region('main')
            out[url] = {'first_status': first.status_code, 'first_location': first['Location'],
                        'status': r.status_code, 'viewing': main[main.find('Viewing'):main.find('Viewing') + 60],
                        'cards': cards(p)}
        self.expect(out)

    def test_unknown_tag_redirects(self):
        r = self.get('/blog/tags/no-such-tag/')
        msgs = [str(m) for m in get_messages(r.wsgi_request)]
        r2, p2 = self.view('/blog/tags/no-such-tag/', follow=True)
        self.expect({'status': r.status_code, 'location': r.headers.get('Location') if hasattr(r, 'headers') else r['Location'],
                     'messages': msgs, 'after_follow_text': p2.region('messages'), 'final_status': r2.status_code})

    def test_tags_root_redirects(self):
        r = self.get('/blog/tags/')
        self.expect({'status': r.status_code, 'location': r['Location']})

    def test_detail_fields(self):
        out = {}
        for slug in ('wild-yeast', 'bread-circuses', 'desserts-benefits'):
            r, p = self.view('/blog/%s/' % slug)
            main = p.region('main')
            out[slug] = {'status': r.status_code, 'h1': [h[1] for h in p.headings if h[0] == 'h1'],
                         'start': main[:260], 'tags': tag_links(p), 'main': digest(main)}
        self.expect(out)

    def test_admin_preview(self):
        User = get_user_model()
        User.objects.create_superuser('preview-admin', 'a@example.com', 'pw')
        self.client.login(username='preview-admin', password='pw')
        index = BlogIndexPage.objects.get()
        r = self.get('/admin/pages/%d/view_draft/' % index.id)
        p = __import__('tests.helpers', fromlist=['Page']).Page(r.content.decode('utf-8'))
        self.expect({'status': r.status_code, 'cards': cards(p), 'tags': tag_links(p)})
