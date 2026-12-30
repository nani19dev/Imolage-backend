from django.core.cache import cache
from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()

    def register(self, password):
        return self.client.post("/api/user/register/", {
            "username": "sam", "email": "sam@example.com", "password": password})

    def test_password_rules(self):
        self.assertEqual(self.register("1").status_code, 400)
        self.assertEqual(self.register("long-Enough-phrase-42").status_code, 201)

    def test_login_is_throttled(self):
        codes = [self.client.post("/api/token/", {"username": "a", "password": "b"}).status_code
                 for _ in range(11)]
        self.assertEqual(codes[-1], 429)

    def test_healthcheck(self):
        self.assertEqual(self.client.get("/api/core/health/").status_code, 200)