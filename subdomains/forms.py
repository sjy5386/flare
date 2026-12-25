from django import forms
from django.utils.translation import gettext_lazy as _

from contacts.models import Contact
from domains.models import Domain
from .models import Subdomain


class SubdomainSearchForm(forms.Form):
    q = forms.CharField(label=_('Name'), max_length=63)
    domain = forms.ModelMultipleChoiceField(queryset=Domain.objects.filter(is_active=True),
                                            widget=forms.CheckboxSelectMultiple)
    hide_unavailable = forms.BooleanField(label=_('Hide unavailable'), required=False)


class SubdomainWhoisForm(forms.Form):
    q = forms.CharField(label=_('Subdomain name'))


class SubdomainContactForm(forms.Form):
    subdomain_name = forms.CharField(label=_('Subdomain name'))
    contacts = forms.MultipleChoiceField(label=_('Contacts'), choices=[
        ('registrant', _('Registrant')), ('admin', _('Admin')), ('tech', _('Tech')), ('billing', _('Billing'))
    ], widget=forms.CheckboxSelectMultiple)
    your_name = forms.CharField(label=_('Your name'))
    your_email = forms.EmailField(label=_('Your email'))
    subject = forms.CharField(label=_('Subject'))
    message = forms.CharField(label=_('Message'), widget=forms.Textarea)


class SubdomainForm(forms.ModelForm):
    ROLES = {
        'registrant': _('Registrant'),
        'admin': _('Admin'),
        'tech': _('Tech'),
        'billing': _('Billing'),
    }

    def __init__(self, user, *args, **kwargs):
        super(SubdomainForm, self).__init__(*args, **kwargs)
        contact_queryset = Contact.objects.filter(user=user)
        contacts = list(contact_queryset[:2])
        for role, label in self.ROLES.items():
            # Keep the current contact when editing; preselect the only one when creating.
            initial = getattr(self.instance, f'{role}_id') or (contacts[0].id if len(contacts) == 1 else None)
            self.fields[role] = forms.ModelChoiceField(label=label, queryset=contact_queryset, initial=initial)

    class Meta:
        model = Subdomain
        fields = ['name', 'domain', 'is_private']
        labels = {
            'name': _('Name'),
            'domain': _('Domain'),
            'is_private': _('Hide contact details in WHOIS'),
        }
