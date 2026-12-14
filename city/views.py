from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from . import ai
from .forms import ReportForm
from .models import CATEGORIES, Report


def index(request):
    form = ReportForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            data = ai.classify(form.cleaned_data["text"])
        except ai.AIError as exc:
            messages.error(request, str(exc))  # ештеңе сақталмайды, мәтін формада қалады
        else:
            r = Report.objects.create(text=form.cleaned_data["text"].strip(), **data)
            return redirect("detail", pk=r.pk)
    stats = {row["category"]: row["n"] for row in Report.objects.values("category").annotate(n=Count("id"))}
    rows = [(CATEGORIES[k], stats.get(k, 0)) for k in CATEGORIES]
    return render(request, "city/index.html", {"form": form, "rows": rows, "total": Report.objects.count(),
                                               "latest": Report.objects.all()[:5]})


def detail(request, pk):
    return render(request, "city/detail.html", {"r": get_object_or_404(Report, pk=pk)})


def reports(request):
    cat = request.GET.get("c", "")
    qs = Report.objects.all()
    if cat in CATEGORIES:
        qs = qs.filter(category=cat)
    return render(request, "city/reports.html", {"reports": qs, "cats": CATEGORIES, "cat": cat})
