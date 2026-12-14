from django.core.management.base import BaseCommand

from city.models import Report

# Жасанды (синтетикалық) тұрғын өтініштері — нақты адамдардың деректері емес.
DEMO = [
    ("Көшедегі шұңқыр көлік дөңгелегін бүлдіріп жатыр, Сәтбаев көшесі 5 жанында.", "roads", "medium", "Жол жөндеу басқармасы"),
    ("Подъезд алдындағы көше шамы екі апта жанбайды, қараңғыда қауіпті.", "lighting", "medium", "Көше жарығы қызметі"),
    ("Контейнер толып кеткен, қоқыс жерге шашылып жатыр, иіс шығады.", "waste", "medium", "Коммуналдық тазалық қызметі"),
    ("Үйде ыстық су үш күннен бері жоқ, балалар бар.", "water", "high", "Су және жылу қызметі"),
    ("Автобус 12 кестеге сай келмейді, таңертең жарты сағат күтеміз.", "transport", "low", "Қоғамдық көлік басқармасы"),
    ("Балалар алаңындағы орындық сынған, шеге шығып тұр.", "yard", "high", "Абаттандыру бөлімі"),
]


class Command(BaseCommand):
    help = "Көрсетілім үшін бірнеше жасанды өтініш қосады (ЖИ шақырылмайды)."

    def handle(self, *a, **kw):
        Report.objects.filter(is_demo=True).delete()
        for text, cat, urg, service in DEMO:
            Report.objects.create(text=text, category=cat, urgency=urg, service=service, is_demo=True,
                                  summary=text.split(",")[0][:120], next_step="Өтініш қызметке жіберілді (жасанды дерек).")
        self.stdout.write(f"{len(DEMO)} жасанды өтініш қосылды")
