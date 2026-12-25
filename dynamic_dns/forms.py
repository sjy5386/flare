from django import forms
from django.utils.translation import gettext_lazy as _

from .models import AuthenticationToken


class AuthenticationTokenForm(forms.ModelForm):
    class Meta:
        model = AuthenticationToken
        fields = ('name', 'record',)
        labels = {
            'name': _('Name'),
            'record': _('Record'),
        }
