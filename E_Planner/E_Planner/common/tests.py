from django.template import Context, Template
from django.test import SimpleTestCase


class TemplateTagsTests(SimpleTestCase):
    def test_starts(self):
        out = Template('{% load common_tags %}{{ 4|stars }}').render(Context())
        self.assertEqual(out, '★★★★☆')
