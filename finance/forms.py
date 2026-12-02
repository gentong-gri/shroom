from django import forms
from django.utils import timezone

from tenancy.forms.base import style_fields

from .models import Account


class AccountForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ["name", "report_group", "is_active"]
        labels = {"name": "Nama akun", "report_group": "Grup laporan", "is_active": "Aktif"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)
        self.fields["report_group"].required = True

    def clean_report_group(self):
        group = self.cleaned_data["report_group"]
        allowed = self.instance.REPORT_GROUPS_BY_TYPE.get(self.instance.account_type, set())
        if group not in allowed:
            raise forms.ValidationError("Grup laporan tidak cocok dengan tipe akun.")
        return group


class JournalForm(forms.Form):
    date = forms.DateField(label="Tanggal", widget=forms.DateInput(attrs={"type": "date"}))
    description = forms.CharField(label="Keterangan", max_length=200, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)
        if not self.is_bound:
            self.fields["date"].initial = timezone.localdate()


class OpeningForm(forms.Form):
    cutover_date = forms.DateField(label="Tanggal cutover", widget=forms.DateInput(attrs={"type": "date"}))
    notes = forms.CharField(label="Catatan", required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)

    def clean_cutover_date(self):
        from calendar import monthrange

        value = self.cleaned_data["cutover_date"]
        last_day = monthrange(value.year, value.month)[1]
        if value.day != last_day:
            raise forms.ValidationError("Tanggal cutover harus akhir bulan.")
        return value


class ReverseForm(forms.Form):
    date = forms.DateField(label="Tanggal pembalik", widget=forms.DateInput(attrs={"type": "date"}))
    reason = forms.CharField(label="Alasan", max_length=300, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        style_fields(self)
        if not self.is_bound:
            self.fields["date"].initial = timezone.localdate()

