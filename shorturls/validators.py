from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_filter_long_url(value):
    from .models import Filter
    if not Filter.filter_all(value):
        raise ValidationError(_('This string is not allowed.'))
