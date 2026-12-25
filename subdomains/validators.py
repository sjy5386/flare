import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_domain_name(value):
    if not re.match('^[a-z0-9][a-z0-9-]*[a-z0-9]$', value.lower()):
        raise ValidationError(_('This is an invalid name.'))


def validate_reserved_name(value):
    from .models import ReservedName
    if len(ReservedName.objects.filter(name=value)) > 0:
        raise ValidationError(_('This name is reserved.'))
