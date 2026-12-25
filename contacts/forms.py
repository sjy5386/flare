from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Contact


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        exclude = ['created_at', 'updated_at', 'user']
        labels = {
            'name': _('Name'),
            'organization': _('Organization'),
            'street': _('Street'),
            'city': _('City'),
            'state_province': _('State/Province'),
            'postal_code': _('Postal code'),
            'country': _('Country'),
            'phone': _('Phone'),
            'fax': _('Fax'),
            'email': _('Email'),
        }
        help_texts = {
            'country': _('Two-letter country code, e.g. US'),
            'phone': _('Country code, a dot, then the number, e.g. +1.1234567890'),
            'fax': _('Same format as the phone number'),
        }
