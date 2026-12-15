"""A7. 매장(목록 · 상세 · 영업시간 · 영업 중 여부 · 지도 · 위경도 검증)."""
from datetime import datetime

from django.core.exceptions import ValidationError

from bakerydemo.locations.models import LocationPage
from .helpers import OriginalSiteTestCase, digest

SLUGS = None


class LocationTests(OriginalSiteTestCase):

    def slugs(self):
        return list(LocationPage.objects.order_by('title').values_list('slug', flat=True))

    def test_list_order(self):
        r, p = self.view('/locations/')
        self.expect({'status': r.status_code, 'text': p.region('main'),
                     'links': p.links_in('main')})

    def test_detail_fields(self):
        out = {}
        for slug in self.slugs():
            r, p = self.view('/locations/%s/' % slug)
            main = p.region('main')
            out[slug] = {'status': r.status_code, 'h1': [h[1] for h in p.headings if h[0] == 'h1'],
                         'start': main[:200], 'main': digest(main)}
        self.expect(out)

    def test_opening_hours_table(self):
        out = {}
        for slug in self.slugs():
            r, p = self.view('/locations/%s/' % slug)
            main = p.region('main')
            i = main.index('Opening hours')
            j = main.index('Address')
            out[slug] = main[i:j]
        self.expect(out)

    def test_open_status_frozen_time(self):
        # 고정 시각 2022-04-11(월). 시각을 바꿔 경계(시작 · 종료 정각, 휴무일, 밤)도 본다.
        moments = {'mon 10:00': datetime(2022, 4, 11, 10, 0), 'mon 03:00': datetime(2022, 4, 11, 3, 0),
                   'sun 12:00': datetime(2022, 4, 10, 12, 0), 'sat 12:00': datetime(2022, 4, 9, 12, 0),
                   'wed 23:59': datetime(2022, 4, 13, 23, 59)}
        out = {}
        for label, when in moments.items():
            self.freeze(when)
            row = {}
            for slug in self.slugs():
                r, p = self.view('/locations/%s/' % slug)
                main = p.region('main')
                row[slug] = 'open' if 'currently open' in main else ('closed' if 'currently closed' in main else '?')
            out[label] = row
        # 시작 · 종료 정각: 각 매장의 첫 영업 시간대의 경계
        edges = {}
        for loc in LocationPage.objects.order_by('title'):
            h = loc.hours_of_operation.filter(opening_time__isnull=False).order_by('id').first()
            if not h:
                continue
            days = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
            d = days.index(h.day)
            for tag, t in (('opening', h.opening_time), ('closing', h.closing_time)):
                self.freeze(datetime(2022, 4, 11 + d, t.hour, t.minute, t.second))
                edges['%s %s %s' % (loc.slug, h.day, tag)] = loc.is_open()
        self.expect({'status_text': out, 'boundaries': edges})

    def test_map_context(self):
        out = {}
        for slug in self.slugs():
            r = self.get('/locations/%s/' % slug)
            c = r.context
            out[slug] = {'lat': c['lat'], 'long': c['long'], 'key': c['google_map_api_key']}
        self.expect(out)

    def test_lat_long_validation(self):
        out = {}
        base = LocationPage.objects.first()
        for value in ('64.144367, -21.939182', '64,-21', '-1.5,2', '64.1,-21.9', 'abc', '64.1', '64.1;21.9', '', '1.,2', '+1,2'):
            base.lat_long = value
            try:
                base.clean_fields(exclude=[f.name for f in base._meta.fields if f.name != 'lat_long'])
                out[value] = 'ok'
            except ValidationError as e:
                out[value] = e.message_dict['lat_long']
        self.expect(out)
