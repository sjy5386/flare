from django import forms
from django.utils.translation import gettext_lazy as _

from .models import ShortUrl


class ShortUrlForm(forms.ModelForm):
    class Meta:
        model = ShortUrl
        fields = ['domain', 'name', 'long_url']
        labels = {
            'domain': _('Domain'),
            'name': _('Name'),
            'long_url': _('Long URL'),
        }
