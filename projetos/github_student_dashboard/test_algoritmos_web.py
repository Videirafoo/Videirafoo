import unittest

from projetos.github_student_dashboard.web import create_app


class AlgorithmsWebTest(unittest.TestCase):
    def test_route_navigation_sitemap_and_script(self):
        client = create_app().test_client()
        response = client.get("/algoritmos")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laborat", response.data)
        self.assertIn(b"/static/algoritmos.js", response.data)
        for url in ("/", "/laboratorio", "/sitemap.xml"):
            self.assertIn(b"/algoritmos", client.get(url).data)
        script = client.get("/static/algoritmos.js")
        self.assertEqual(script.status_code, 200)
        script.close()
