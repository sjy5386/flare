from django import forms

from .models import Contact


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        exclude = ['created_at', 'updated_at', 'user']
        help_texts = {
            'country': 'Two-letter country code, e.g. US',
            'phone': 'Country code, a dot, then the number, e.g. +1.1234567890',
            'fax': 'Same format as the phone number',
        }
