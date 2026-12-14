"""Желісіз тесттер: Gemini орнына settings.CITY_PROVIDER."""
from django.test import TestCase, override_settings
from django.urls import reverse

from . import ai
from .models import Report

POTHOLE = "Абай көшесі 12 үйдің алдында терең шұңқыр пайда болды, көліктер өте алмай тұр."
GOOD = {"category": "roads", "urgency": "medium", "service": "Жол жөндеу басқармасы",
        "summary": "Абай көшесіндегі шұңқыр", "next_step": "Өтінішті жол басқармасына жіберіңіз."}


class ClassifyTests(TestCase):
    def test_normal_scenario_saves_report_and_shows_result(self):
        with override_settings(CITY_PROVIDER=lambda t: GOOD):
            r = self.client.post(reverse("index"), {"text": POTHOLE}, follow=True)
        self.assertContains(r, "Жол және тротуар")
        self.assertContains(r, "Жол жөндеу басқармасы")
        self.assertContains(r, "Өтінішті жол басқармасына жіберіңіз.")
        self.assertEqual(Report.objects.count(), 1)
        self.assertEqual(Report.objects.get().category, "roads")

    def test_provider_receives_exact_text(self):
        seen = []
        with override_settings(CITY_PROVIDER=lambda t: seen.append(t) or GOOD):
            self.client.post(reverse("index"), {"text": "  " + POTHOLE + "  "})
        self.assertEqual(seen, [POTHOLE])

    def test_error_scenario_ai_down_saves_nothing_and_keeps_text(self):
        def down(text):
            raise ai.AIError("ЖИ қызметі қазір жауап бермеді. Өтініш сақталмады, кейінірек қайталаңыз.")

        with override_settings(CITY_PROVIDER=down):
            r = self.client.post(reverse("index"), {"text": POTHOLE})
        self.assertContains(r, "Өтініш сақталмады")
        self.assertContains(r, "Абай көшесі 12")  # мәтін формада қалды
        self.assertEqual(Report.objects.count(), 0)

    def test_too_short_text_rejected_before_ai(self):
        called = []
        with override_settings(CITY_PROVIDER=lambda t: called.append(t) or GOOD):
            r = self.client.post(reverse("index"), {"text": "шұңқыр"})
        self.assertContains(r, "тым қысқа")
        self.assertEqual(called, [])
        self.assertEqual(Report.objects.count(), 0)

    def test_invalid_ai_answers_rejected(self):
        bad = [{**GOOD, "category": "aliens"}, {**GOOD, "urgency": "now"}, {**GOOD, "service": " "},
               {**GOOD, "next_step": ""}, "мәтін", {"category": "roads"}]
        for b in bad:
            with override_settings(CITY_PROVIDER=lambda t, b=b: b):
                self.client.post(reverse("index"), {"text": POTHOLE})
        self.assertEqual(Report.objects.count(), 0)

    def test_too_long_text_rejected(self):
        with self.assertRaises(ai.AIError):
            ai.classify("а" * (ai.MAX_LEN + 1))


class PagesTests(TestCase):
    def setUp(self):
        Report.objects.create(text="x" * 20, category="roads", urgency="high", service="S", summary="Жол", next_step="n")
        Report.objects.create(text="y" * 20, category="waste", urgency="low", service="S", summary="Қоқыс", next_step="n")

    def test_stats_on_home(self):
        r = self.client.get(reverse("index"))
        self.assertContains(r, "Санаттар бойынша (2)")

    def test_filter_by_category(self):
        r = self.client.get(reverse("reports") + "?c=waste")
        self.assertContains(r, "Қоқыс")
        self.assertNotContains(r, "Жол —")

    def test_detail_404(self):
        self.assertEqual(self.client.get(reverse("detail", args=[999])).status_code, 404)
