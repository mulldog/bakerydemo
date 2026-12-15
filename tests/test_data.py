"""C. 데이터 보존: 예제 데이터(= 원본 DB)의 개수."""
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from taggit.models import Tag
from wagtail.contrib.forms.models import FormSubmission
from wagtail.contrib.redirects.models import Redirect
from wagtail.documents.models import Document
from wagtail.images.models import Image

from bakerydemo.base.models import FooterText, People
from bakerydemo.breads.models import BreadIngredient, BreadType, Country
from .compat import Collection, Page, Query
from .helpers import OriginalSiteTestCase


class DataTests(OriginalSiteTestCase):

    def test_page_counts_by_type(self):
        from django.contrib.contenttypes.models import ContentType
        out = {}
        for ct in ContentType.objects.filter(app_label__in=['base', 'blog', 'breads', 'locations', 'wagtailcore']).order_by('app_label', 'model'):
            n = Page.objects.filter(content_type=ct).count()
            if n:
                out['%s.%s' % (ct.app_label, ct.model)] = n
        self.expect({'total': Page.objects.count(), 'live': Page.objects.filter(live=True).count(), 'by_type': out})

    def test_image_and_document_counts(self):
        self.expect({'images': Image.objects.count(), 'documents': Document.objects.count(),
                     'collections': Collection.objects.count()})

    def test_snippet_counts(self):
        self.expect({'country': Country.objects.count(), 'breadtype': BreadType.objects.count(),
                     'ingredient': BreadIngredient.objects.count(), 'people': People.objects.count(),
                     'footertext': FooterText.objects.count(), 'tags': Tag.objects.count()})

    def test_migrations_all_applied(self):
        ex = MigrationExecutor(connection)
        self.expect({'unapplied': ex.migration_plan(ex.loader.graph.leaf_nodes())})

    def test_forms_queries_redirects(self):
        self.expect({'submissions': FormSubmission.objects.count(), 'queries': Query.objects.count(),
                     'query_hits': [(q.query_string, q.hits) for q in Query.objects.order_by('query_string')],
                     'redirects': Redirect.objects.count()})
