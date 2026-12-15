"""A8. 갤러리."""
from wagtail.images.models import Image

from bakerydemo.base.models import GalleryPage
from .helpers import OriginalSiteTestCase


class GalleryTests(OriginalSiteTestCase):
    extras = ('gallery',)

    def test_images_of_collection(self):
        gallery = GalleryPage.objects.get(slug='gallery')
        titles = list(Image.objects.filter(collection=gallery.collection).values_list('title', flat=True))
        r, p = self.view('/gallery/')
        main = p.region('main')
        self.expect({'status': r.status_code, 'collection_image_count': len(titles),
                     'all_titles_visible': all(t in main for t in titles),
                     'captions_in_order': [t for t in titles if t in main], 'main': main})

    def test_empty_collection_and_header(self):
        # [원본 버그 표시] tags/gallery.html 이 반복 안에서 `{{ image.title }}`(정의 안 된 변수)를 찍어
        # 빈 글만 나온다. 캡션은 figcaption 에서 이미 나오므로 화면에 영향이 없다. 지금 동작 그대로 둔다.
        r, p = self.view('/empty-gallery/')
        self.expect({'status': r.status_code, 'h1': [h[1] for h in p.headings if h[0] == 'h1'], 'main': p.region('main')})
