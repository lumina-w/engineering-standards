from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from drf_spectacular.generators import SchemaGenerator

DOCS_URLS = ["/api/v1/schema/", "/api/v1/docs/", "/api/v1/redoc/"]


@override_settings(ALLOWED_HOSTS=["testserver"])
class ApiReferenceAccessTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()
        cls.staff = User.objects.create_user("staff", password="unused", is_staff=True)
        cls.member = User.objects.create_user("member", password="unused")

    def test_anonymous_is_refused(self):
        for url in DOCS_URLS:
            with self.subTest(url=url):
                self.assertIn(self.client.get(url).status_code, (401, 403))

    def test_non_staff_is_refused(self):
        self.client.force_login(self.member)
        for url in DOCS_URLS:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_staff_session_is_allowed(self):
        self.client.force_login(self.staff)
        for url in DOCS_URLS:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_docs_assets_are_self_hosted(self):
        self.client.force_login(self.staff)
        for url in ["/api/v1/docs/", "/api/v1/redoc/"]:
            with self.subTest(url=url):
                html = self.client.get(url).content.decode()
                self.assertIn("/static/drf_spectacular_sidecar/", html)
                self.assertNotIn("cdn.jsdelivr.net", html)

    def test_schema_is_valid_without_warnings(self):
        call_command("spectacular", "--validate", "--fail-on-warn", "--file", "/dev/null")


@override_settings(ROOT_URLCONF="tests.urls_with_internal")
class InternalRoutesExclusionTests(TestCase):
    def test_internal_routes_are_not_in_the_schema(self):
        paths = SchemaGenerator().get_schema(request=None, public=True)["paths"]
        self.assertIn("/api/v1/things/", paths)
        self.assertFalse([path for path in paths if "/internal/" in path])
