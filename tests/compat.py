"""Wagtail 2.16(원본)과 8.x 양쪽에서 같은 테스트가 돌도록 가져오기 위치만 맞춘다. 동작은 바꾸지 않는다."""
try:
    from wagtail.models import Collection, Locale, Page  # noqa: F401  (Wagtail 3+)
except ImportError:
    from wagtail.core.models import Collection, Locale, Page  # noqa: F401  (Wagtail 2.x)

try:
    from wagtail.search.models import Query  # noqa: F401  (Wagtail 2.x)
except ImportError:
    from wagtail.contrib.search_promotions.models import Query  # noqa: F401  (Wagtail 4+)
