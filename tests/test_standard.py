"""A3. 일반 페이지(About)."""
from .helpers import OriginalSiteTestCase, digest


class StandardPageTests(OriginalSiteTestCase):

    def test_title_intro_image_body(self):
        # [원본 동작] 템플릿은 introduction 을 출력하지 않는다. 제목 · 대표 이미지 · 본문만 나온다.
        r, p = self.view('/about/')
        self.expect({
            'status': r.status_code, 'title': p.title, 'h1': [h[1] for h in p.headings if h[0] == 'h1'],
            'has_image': 'img' in r.content.decode('utf-8'), 'main': digest(p.region('main')),
        })

    def test_sidebar_and_toc(self):
        # [원본 동작] 템플릿이 sidebar_menu · table_of_contents_menu 태그를 부르지 않는다(키 목록 그대로 기록).
        r, p = self.view('/about/')
        html = r.content.decode('utf-8')
        self.expect({'in this section': 'In this section' in html, 'on this page': 'On this page' in html})
