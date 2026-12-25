from types import SimpleNamespace as NS

from django.test import SimpleTestCase

from utils.matching import rank


def mk(title, desc, skills):
    return NS(title=title, description=desc, skills=NS(all=lambda: [NS(name=s) for s in skills]))


class MatchingTests(SimpleTestCase):
    TEXT = "Python developer. Built Django REST API with MySQL and Git. Familiar with HTML and CSS."

    def test_ranking_and_missing_skills(self):
        good = mk("Python Django Developer", "Build web APIs with Django and MySQL", ["python", "django", "mysql"])
        poor = mk("Android Developer", "Build Kotlin mobile apps", ["kotlin", "android", "flutter"])
        res = rank(self.TEXT, {"python", "django", "mysql", "git"}, [poor, good])
        self.assertIs(res[0]["job"], good)
        self.assertGreater(res[0]["score"], res[1]["score"])
        self.assertEqual(res[1]["missing"], ["kotlin", "android", "flutter"])
        self.assertTrue(all(0 <= r["score"] <= 100 for r in res))

    def test_job_without_skills_uses_text_similarity(self):
        res = rank(self.TEXT, set(), [mk("Python Developer", "Django API MySQL", [])])
        self.assertGreater(res[0]["score"], 0)

    def test_empty_jobs(self):
        self.assertEqual(rank(self.TEXT, set(), []), [])
