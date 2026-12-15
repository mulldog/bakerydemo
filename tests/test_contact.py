"""A9. 문의 폼."""
from django.core import mail

from wagtail.contrib.forms.models import FormSubmission

from .helpers import OriginalSiteTestCase

GOOD = {'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com', 'purpose': 'Comment', 'body': 'Nice bread'}


class ContactTests(OriginalSiteTestCase):

    def test_form_fields(self):
        r, p = self.view('/contact-us/')
        form = [f for f in p.forms if f['method'] == 'post'][0]
        self.expect({'labels': p.labels, 'controls': form['controls'],
                     'required_marks': p.region('main').count('*'), 'help': 'What' in p.region('main')})

    def test_get_shows_form(self):
        r, p = self.view('/contact-us/')
        self.expect({'status': r.status_code, 'title': p.title, 'h1': [h[1] for h in p.headings if h[0] == 'h1'],
                     'post_forms': len([f for f in p.forms if f['method'] == 'post'])})

    def test_post_valid_thank_you(self):
        before = FormSubmission.objects.count()
        r, p = self.view('/contact-us/') if False else (None, None)
        r = self.client.post('/contact-us/', GOOD)
        from .helpers import Page
        p = Page(r.content.decode('utf-8'))
        m = mail.outbox[0] if mail.outbox else None
        self.expect({'status': r.status_code, 'main': p.region('main'), 'saved': FormSubmission.objects.count() - before,
                     'mails': len(mail.outbox),
                     'mail': m and {'from': m.from_email, 'to': m.to, 'subject': m.subject}})

    def test_post_invalid_redisplay(self):
        # [원본 동작] 템플릿은 subject 필드의 오류만 글로 보여 준다. 다른 필드를 비우면 폼만 다시 나온다.
        before = FormSubmission.objects.count()
        from .helpers import Page
        out = {}
        for missing in ('subject', 'your_name', 'body', 'your_email'):
            data = dict(GOOD)
            data[missing] = ''
            r = self.client.post('/contact-us/', data)
            p = Page(r.content.decode('utf-8'))
            out[missing] = {'status': r.status_code, 'shows_form': bool(p.forms), 'error_text': p.region('main')[:0] or
                            [t for t in ('required', 'This field') if t in p.region('main')],
                            'thanks': 'Thanks!' in p.region('main')}
        self.expect({'cases': out, 'saved': FormSubmission.objects.count() - before, 'mails': len(mail.outbox)})

    def test_csrf_field_present(self):
        r, p = self.view('/contact-us/')
        self.expect({'csrf_input': any(i.get('name') == 'csrfmiddlewaretoken' for i in p.inputs)})
