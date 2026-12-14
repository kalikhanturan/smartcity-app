from django import forms


class ReportForm(forms.Form):
    text = forms.CharField(label="Мәселені сипаттаңыз", widget=forms.Textarea(
        attrs={"rows": 5, "placeholder": "Мысалы: Абай көшесі 12 үйдің алдындағы шұңқыр үлкейіп, көліктер өте алмай тұр..."}))
