"""기능 테스트 공용 도구.

지키는 것은 「옳은 동작」이 아니라 「2022년 원본의 지금 동작」이다.
- 기대값은 tests/expected/<기능>.json 에 있고, 원본(Wagtail 2.16.3)이 실제로 낸 출력이다.
- 확인은 유저가 보는 글 · 순서 · 링크로 한다. CSS 클래스, 태그 구조, 이미지 파일 이름은 보지 않는다.
- 이 파일은 기대값 폴더에 쓰지 않는다(읽기만 한다).
"""
import contextlib
import hashlib
import io
import json
import re
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

from django.core.files.base import ContentFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings

import tempfile

EXPECTED_DIR = Path(__file__).resolve().parent / 'expected'

# 시각이 바뀌면 값이 바뀌는 곳(locations.models 의 datetime.now)을 고정한다. 2022-04-11 은 월요일.
FROZEN_NOW = datetime(2022, 4, 11, 10, 0, 0)


class FrozenDateTime(datetime):
    now_value = FROZEN_NOW

    @classmethod
    def now(cls, tz=None):
        return cls.now_value


# ---------------------------------------------------------------- HTML → 유저가 보는 것

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
SKIP_TEXT = {'script', 'style', 'title'}


def norm(text):
    return re.sub(r'\s+', ' ', text or '').strip()


class Page:
    """응답 HTML에서 유저가 보는 것만 꺼낸다."""

    def __init__(self, html):
        self.title = ''
        self.regions = {}      # 이름 → 보이는 글
        self.links = []        # {'text','href','region'}
        self.headings = []     # (h1~h6, 글, region)
        self.forms = []        # {'action','method','controls':[(tag,type,name)]}
        self.labels = []       # label 글
        self.scripts = []      # script src
        self.ids = set()
        self.buttons = []      # 속성 dict
        self.inputs = []       # 속성 dict
        self._parse(html)

    def region(self, name):
        return norm(self.regions.get(name, ''))

    def links_in(self, region):
        return [[l['text'], l['href']] for l in self.links if region in l['regions']]

    def text(self):
        return self.region('body')

    # -- 내부
    def _parse(self, html):
        outer = self
        stack = []            # (tag, [region names pushed])
        links = []            # 열린 a
        heads = []
        state = {'in_title': False, 'form': None, 'label': None, 'select': None}

        class P(HTMLParser):
            def handle_starttag(self, tag, attrs):
                a = dict(attrs)
                if a.get('id'):
                    outer.ids.add(a['id'])
                if tag == 'title':
                    state['in_title'] = True
                names = []
                if tag == 'body':
                    names.append('body')
                if tag in ('main', 'footer'):
                    names.append(tag)
                if a.get('role') == 'banner':
                    names.append('header')
                if a.get('aria-label') and tag == 'nav':
                    names.append('nav:' + a['aria-label'])
                if a.get('role') == 'alertdialog' and 'main' not in self._active():
                    names.append('messages')
                if tag not in VOID:
                    stack.append((tag, names))
                for n in names:
                    outer.regions.setdefault(n, '')
                if tag == 'a':
                    links.append({'text': '', 'href': a.get('href'), 'regions': set(self._active())})
                if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                    heads.append([tag, '', set(self._active())])
                if tag == 'form':
                    state['form'] = {'action': a.get('action'), 'method': (a.get('method') or 'get').lower(), 'controls': []}
                    outer.forms.append(state['form'])
                if tag == 'label':
                    state['label'] = ''
                if tag in ('input', 'select', 'textarea', 'button') and state['form'] is not None:
                    state['form']['controls'].append([tag, a.get('type'), a.get('name')])
                if tag == 'input':
                    outer.inputs.append(a)
                if tag == 'button':
                    outer.buttons.append(a)
                if tag == 'script' and a.get('src'):
                    outer.scripts.append(a['src'])
                if tag == 'br' or tag == 'p' or tag in ('li', 'div', 'h1', 'h2', 'h3', 'h4'):
                    self._add(' ')

            def handle_startendtag(self, tag, attrs):
                self.handle_starttag(tag, attrs)

            def handle_endtag(self, tag):
                if tag == 'title':
                    state['in_title'] = False
                if tag == 'a' and links:
                    l = links.pop()
                    l['text'] = norm(l['text'])
                    outer.links.append(l)
                if tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6') and heads:
                    h = heads.pop()
                    outer.headings.append([h[0], norm(h[1]), sorted(h[2])])
                if tag == 'label' and state['label'] is not None:
                    outer.labels.append(norm(state['label']))
                    state['label'] = None
                if tag == 'form':
                    state['form'] = None
                for i in range(len(stack) - 1, -1, -1):
                    if stack[i][0] == tag:
                        del stack[i:]
                        break
                self._add(' ')

            def _active(self):
                out = []
                for _, names in stack:
                    out.extend(names)
                return out

            def _add(self, text):
                for n in set(self._active()):
                    outer.regions[n] = outer.regions.get(n, '') + text
                for l in links:
                    l['text'] += text
                for h in heads:
                    h[1] += text
                if state['label'] is not None:
                    state['label'] += text

            def handle_data(self, data):
                if state['in_title']:
                    outer.title += data
                    return
                if stack and stack[-1][0] in SKIP_TEXT:
                    return
                if any(t in SKIP_TEXT for t, _ in stack):
                    return
                self._add(data)

        P(convert_charrefs=True).feed(html)
        self.title = norm(self.title)


def digest(text):
    """긴 본문은 글의 처음 · 끝 · 낱말 수 · 해시로 고정한다(글이 한 글자라도 바뀌면 깨진다)."""
    t = norm(text)
    return {'head': t[:70], 'tail': t[-70:], 'words': len(t.split()), 'sha1': hashlib.sha1(t.encode('utf-8')).hexdigest()[:12]}


# ---------------------------------------------------------------- 기대값

class ExpectedMixin:
    """expect(실제값) 으로 tests/expected/<기능>.json 의 기대값과 비교한다."""

    _expected_cache = {}

    def _feature(self):
        return self.__class__.__module__.split('.')[-1].replace('test_', '', 1)

    @classmethod
    def _load_expected(cls, feature):
        if feature not in cls._expected_cache:
            path = EXPECTED_DIR / (feature + '.json')
            cls._expected_cache[feature] = (
                json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
            )
        return cls._expected_cache[feature]

    def expect(self, actual, label=''):
        feature = self._feature()
        key = self._testMethodName + ('/' + label if label else '')
        # JSON 으로 오가도 같은 꼴로 만든다(튜플 → 리스트 등)
        actual = json.loads(json.dumps(actual, ensure_ascii=False, default=str))
        table = self._load_expected(feature)
        if table is None:
            self.fail('기대값 파일이 없다: tests/expected/%s.json' % feature)
        if key not in table:
            self.fail('기대값이 없다: %s.json 의 "%s"' % (feature, key))
        self.assertEqual(table[key], actual, '원본이 낸 값과 다르다: %s :: %s' % (feature, key))


# ---------------------------------------------------------------- 데이터

class OriginalSiteTestCase(ExpectedMixin, TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data)를 넣고, 시각을 고정한다.

    extras: 예제 데이터만으로는 keep.md 의 값(12개씩, 10개씩, h2~h4 …)을 시험할 수 없어서 더하는 데이터.
    쓰는 테스트만 켠다. 켜지 않으면 예제 데이터 그대로다.
    """
    extras = ()

    @classmethod
    def setUpClass(cls):
        media = tempfile.TemporaryDirectory(prefix='bakery-media-')
        cls.addClassCleanup(media.cleanup)
        cls.media_root = media.name
        override = override_settings(MEDIA_ROOT=media.name)
        override.enable()
        cls.addClassCleanup(override.disable)
        freeze = mock.patch('bakerydemo.locations.models.datetime', FrozenDateTime)
        freeze.start()
        cls.addClassCleanup(freeze.stop)
        super().setUpClass()

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command('load_initial_data')
        for name in cls.extras:
            getattr(Extras, name)()
        cls.client_class = Client

    @staticmethod
    def freeze(when):
        FrozenDateTime.now_value = when

    def tearDown(self):
        FrozenDateTime.now_value = FROZEN_NOW

    def get(self, url, **kw):
        return self.client.get(url, **kw)

    def view(self, url, **kw):
        r = self.client.get(url, **kw)
        return r, Page(r.content.decode('utf-8'))


# ---------------------------------------------------------------- 추가 데이터(표시: [추가])

class Extras:
    """keep.md 줄 끝의 값을 시험하려고 더하는 데이터. 원본에서도 같은 데이터로 기대값을 뽑았다."""

    @staticmethod
    def breads():
        """[추가] 라이브 빵 14개(합 25개 → 12개씩 3쪽)와 비공개 빵 1개."""
        from wagtail.images.models import Image
        from bakerydemo.breads.models import BreadPage, BreadsIndexPage, BreadType, Country
        parent = BreadsIndexPage.objects.get()
        image = Image.objects.order_by('id').first()
        country = Country.objects.order_by('id').first()
        btype = BreadType.objects.order_by('id').first()
        for i in range(1, 15):
            p = BreadPage(
                title='Extra loaf %02d' % i, slug='extra-loaf-%02d' % i,
                introduction='An extra loaf for paging.', image=image,
                origin=country, bread_type=btype,
                first_published_at=datetime(2021, 1, i, 9, 0, tzinfo=timezone.utc))
            parent.add_child(instance=p)
        hidden = BreadPage(
            title='Hidden loaf', slug='hidden-loaf', introduction='Not published.',
            live=False, image=image, origin=country, bread_type=btype)
        parent.add_child(instance=hidden)

    @staticmethod
    def unpublished():
        """[추가] 비공개 블로그 글 1개와 비공개 매장 1개."""
        from bakerydemo.blog.models import BlogIndexPage, BlogPage
        from bakerydemo.locations.models import LocationPage, LocationsIndexPage
        BlogIndexPage.objects.get().add_child(instance=BlogPage(
            title='Draft blog post', slug='draft-blog-post', live=False, show_in_menus=True,
            introduction='Secret draft.', date_published=date(2021, 5, 5)))
        LocationsIndexPage.objects.get().add_child(instance=LocationPage(
            title='Draft location', slug='draft-location', live=False,
            address='Secret street 1', lat_long='1.5, 2.5'))

    @staticmethod
    def menu_child():
        """[추가] 블로그 글 하나를 메뉴에 넣는다(예제 데이터에는 하위 메뉴가 없어 드롭다운을 시험할 수 없다)."""
        from bakerydemo.blog.models import BlogPage
        p = BlogPage.objects.get(slug='wild-yeast')
        p.show_in_menus = True
        p.save()

    @staticmethod
    def document():
        """[추가] 문서 1개(원본 DB에는 문서가 0개다)."""
        from wagtail.documents.models import Document
        d = Document(title='Price list')
        d.file.save('price-list.txt', ContentFile(b'bread 3.50\n'), save=True)
        return d

    @staticmethod
    def redirect():
        """[추가] 리다이렉트 1개."""
        from wagtail.contrib.redirects.models import Redirect
        Redirect.objects.create(old_path='/old-bread', redirect_link='/breads/')

    @staticmethod
    def gallery():
        """[추가] 이미지가 없는 컬렉션을 고른 갤러리 페이지."""
        from .compat import Collection
        from bakerydemo.base.models import GalleryPage, HomePage
        empty = Collection.get_first_root_node().add_child(name='Empty shelf')
        HomePage.objects.get().add_child(instance=GalleryPage(
            title='Empty gallery', slug='empty-gallery', introduction='Nothing here yet.',
            collection=empty))

    @staticmethod
    def blocks():
        """[추가] 모든 블록(h2~h4, 굵게·목록·내부 링크·문서 링크, 이미지 캡션, 인용)을 쓴 일반 페이지."""
        from wagtail.images.models import Image
        from bakerydemo.base.models import HomePage, StandardPage
        doc = Extras.document()
        image = Image.objects.order_by('id').first()
        about = StandardPage.objects.get()
        body = [
            {'type': 'heading_block', 'value': {'heading_text': 'Big heading', 'size': 'h2'}},
            {'type': 'heading_block', 'value': {'heading_text': 'Middle heading', 'size': 'h3'}},
            {'type': 'heading_block', 'value': {'heading_text': 'Small heading', 'size': 'h4'}},
            {'type': 'paragraph_block', 'value': (
                '<p>Some <b>bold</b> and <i>italic</i> words with '
                '<a linktype="page" id="%d">a link to About</a> and '
                '<a linktype="document" id="%d">the price list</a>.</p>'
                '<ul><li>first item</li><li>second item</li></ul>' % (about.id, doc.id))},
            {'type': 'image_block', 'value': {
                'image': image.id, 'caption': 'A caption under the picture', 'attribution': 'Photo by Someone'}},
            {'type': 'block_quote', 'value': {'text': 'Bread is life.', 'attribute_name': 'Famous Baker'}},
        ]
        HomePage.objects.get().add_child(instance=StandardPage(
            title='Block showcase', slug='block-showcase', introduction='All the blocks.',
            image=image, body=json.dumps(body)))
