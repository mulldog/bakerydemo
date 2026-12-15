"""A11. 기타 공개 URL."""
import re
from pathlib import Path

from django.contrib.staticfiles import finders
from django.test import override_settings

from wagtail.documents.models import Document
from wagtail.images.models import Image

from .compat import Locale
from .helpers import OriginalSiteTestCase


class PublicTests(OriginalSiteTestCase):
    extras = ('unpublished', 'document', 'redirect', 'breads')

    def test_sitemap_urls(self):
        r = self.get('/sitemap.xml')
        urls = re.findall(r'<loc>([^<]+)</loc>', r.content.decode('utf-8'))
        self.expect({'status': r.status_code, 'content_type': r['Content-Type'], 'count': len(urls), 'urls': urls,
                     'hidden_listed': [u for u in urls if 'draft' in u or 'hidden' in u]})

    def test_document_download(self):
        d = Document.objects.get(title='Price list')
        r = self.get(d.url)
        self.expect({'status': r.status_code, 'url': d.url.replace(str(d.id), '<id>'),
                     'filename_header': r.headers.get('Content-Disposition') if hasattr(r, 'headers') else r['Content-Disposition'],
                     'content': b''.join(r.streaming_content).decode('utf-8') if r.streaming else r.content.decode('utf-8')})

    def test_rendition_files(self):
        # 렌디션 URL 형식(/media/images/<이름>.<필터>.<확장자>)과 파일이 만들어지는 것. /media/ 서빙은 DEBUG 전용이라 못 본다.
        r, p = self.view('/')
        html = r.content.decode('utf-8')
        urls = re.findall(r"url\('([^']+)'\)", html)
        img = Image.objects.order_by('id').first()
        rend = img.get_rendition('fill-285x200-c100')
        self.expect({'hero_url_prefix': [u.rsplit('/', 1)[0] for u in urls],
                     'filter_in_url': 'fill-285x200-c100' in rend.url, 'extension': rend.url.rsplit('.', 1)[1],
                     'rendition_dir': rend.url.rsplit('/', 1)[0],
                     'file_written': (Path(self.media_root) / rend.file.name).exists(),
                     'size': [rend.width, rend.height]})

    def test_redirect_entry(self):
        r = self.get('/old-bread')
        self.expect({'status': r.status_code, 'location': r['Location']})

    def test_static_files_exist(self):
        # head.html 이 부르는 정적 파일이 static 경로에서 찾아진다. 서빙은 DEBUG 전용이라 존재만 본다.
        names = ['css/bootstrap.min.css', 'css/main.css', 'css/font-alegreya.css', 'css/font-lato.css',
                 'css/font-lora.css', 'css/font-open-sans.css', 'js/jquery-1.12.4.min.js', 'js/bootstrap.min.js',
                 'js/html5shiv.min.js', 'js/respond.min.js', 'img/bread-favicon.ico']
        self.expect({n: bool(finders.find(n)) for n in names})
        r, p = self.view('/')
        html = r.content.decode('utf-8')
        self.expect(sorted(set(re.findall(r'(?:href|src)="(/static/[^"]+)"', html))), 'referenced')

    def test_single_locale(self):
        r = self.get('/')
        r2 = self.get('/en/')
        self.expect({'locales': list(Locale.objects.values_list('language_code', flat=True)), 'root': r.status_code,
                     'en_prefix': r2.status_code})
