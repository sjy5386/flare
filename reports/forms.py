from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Report


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        exclude = ['created_at', 'updated_at']
        labels = {
            'your_name': _('Your name'),
            'your_email': _('Your email'),
            'abusive_subdomain_name_or_short_url': _('Abusive subdomain name or short URL'),
            'subject': _('Subject'),
            'body': _('Body'),
        }
