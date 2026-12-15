"""A1. 공통 레이아웃(메뉴 · 로고 · 검색창 · 브레드크럼 · 푸터 · 404)."""
import re

from bakerydemo.base.models import FooterText
from .helpers import OriginalSiteTestCase

NAV = 'nav:Primary site navigation'


class MenuTests(OriginalSiteTestCase):
    extras = ('unpublished', 'menu_child')

    def test_logo_links_home(self):
        r, p = self.view('/breads/')
        self.expect([l for l in p.links_in('header') if l[0] == 'The Wagtail Bakery'])

    def test_top_menu_items_in_order(self):
        # live + in_menu 만 순서대로. 비공개(메뉴에 넣은 초안)와 메뉴 제외 페이지는 없다.
        r, p = self.view('/')
        self.expect({'status': r.status_code, 'links': p.links_in(NAV)})

    def test_active_item_marked(self):
        # 현재 페이지가 속한 메뉴 항목에 active 표시. 눈에 보이는 표시는 CSS 클래스뿐이라 이 클래스만 본다.
        out = {}
        for url in ('/', '/breads/', '/breads/anpan/', '/blog/', '/locations/', '/about/', '/gallery/', '/contact-us/'):
            r = self.get(url)
            html = r.content.decode('utf-8')
            nav = html[html.index('id="main-navigation"'):]
            nav = nav[:nav.index('</nav>')]
            marked = []
            for m in re.finditer(r'<li class="([^"]*)">\s*<a [^>]*>([^<]*)', nav):
                if 'active' in m.group(1).split():
                    marked.append(m.group(2).strip())
            out[url] = [r.status_code, marked]
        self.expect(out)

    def test_dropdown_children(self):
        r, p = self.view('/blog/')
        self.expect({'links': p.links_in(NAV), 'nav_text': p.region(NAV)})

    def test_mobile_toggle_wiring(self):
        # JS 동작은 서버 테스트로 못 본다. ☰ 단추가 가리키는 메뉴가 있고, jquery · bootstrap 이 실린다.
        r, p = self.view('/')
        toggles = [
            {'label': b.get('aria-label'), 'toggle': b.get('data-toggle'), 'target': b.get('data-target')}
            for b in p.buttons if b.get('data-toggle')
        ]
        targets_exist = [t['target'].lstrip('#') in p.ids for t in toggles]
        self.expect({'toggles': toggles, 'targets_exist': targets_exist,
                     'scripts': [s.split('/')[-1] for s in p.scripts]})

    def test_search_form(self):
        r, p = self.view('/')
        self.expect([f for f in p.forms if f['method'] == 'get'])

    def test_breadcrumbs_by_depth(self):
        out = {}
        for url in ('/', '/breads/', '/breads/anpan/', '/blog/wild-yeast/', '/search/?q=bread'):
            r, p = self.view(url)
            out[url] = {'status': r.status_code, 'text': p.region('nav:breadcrumb'), 'links': p.links_in('nav:breadcrumb')}
        self.expect(out)

    def test_footer_text(self):
        r, p = self.view('/')
        with_text = p.region('footer')
        FooterText.objects.all().delete()
        r2, p2 = self.view('/')
        self.expect({'with_snippet': with_text, 'without_snippet': p2.region('footer')})

    def test_missing_page_404(self):
        r, p = self.view('/no-such-page/')
        self.expect({'status': r.status_code, 'title': p.title, 'text': p.text()})
