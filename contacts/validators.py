import re

from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_country(value):
    if len(value) != 2 or not re.match('[A-Z]{2}', value):
        raise ValidationError(_('Please enter your country code. e.g. US'))


def validate_phone(value):
    if not re.match('\+\d{1,3}\.\d+', value):
        raise ValidationError(_('Please enter your phone number. e.g. +1.1234567890'))
