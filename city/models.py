from django.db import models

CATEGORIES = {
    "roads": "Жол және тротуар",
    "lighting": "Көше жарығы",
    "waste": "Қоқыс және тазалық",
    "water": "Су және жылу",
    "transport": "Қоғамдық көлік",
    "yard": "Аула және абаттандыру",
    "other": "Басқа",
}
URGENCY = {"low": "Төмен", "medium": "Орташа", "high": "Жоғары"}


class Report(models.Model):
    text = models.TextField()
    category = models.CharField(max_length=20)
    urgency = models.CharField(max_length=10)
    service = models.CharField(max_length=120)
    next_step = models.TextField()
    summary = models.CharField(max_length=200)
    is_demo = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    @property
    def category_label(self):
        return CATEGORIES.get(self.category, self.category)

    @property
    def urgency_label(self):
        return URGENCY.get(self.urgency, self.urgency)
