from django import forms
from django.utils.translation import gettext_lazy as _

from .models import Record


class DnsRecordForm(forms.ModelForm):
    class Meta:
        model = Record
        exclude = ['created_at', 'updated_at', 'provider_id', 'subdomain_name', 'domain']

    def __init__(self, *args, **kwargs):
        readonly_fields = kwargs.get('readonly_fields', [])
        if 'readonly_fields' in kwargs:
            del kwargs['readonly_fields']
        super(DnsRecordForm, self).__init__(*args, **kwargs)
        for field in ['service', 'protocol', 'priority', 'weight', 'port']:
            self.fields[field].required = False
        for readonly_field in readonly_fields:
            self.fields[readonly_field].widget.attrs.update({
                'readonly': True,
            })


class ZoneImportForm(forms.Form):
    zone = forms.CharField(label=_('Zone'), widget=forms.Textarea,
                           help_text=_('Name TTL Class Type Data e.g. example 3600 IN A 127.0.0.1'))
