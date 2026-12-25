from django.http import HttpRequest
from django.utils.translation import gettext_lazy as _

from base.http import get_remote_ip_address
from base.settings.common import SITE_NAME, SITE_DOMAIN_NAME

# Text used by static/flare/flare.js, keyed by its English source.
JS_STRINGS = {
    'UUID': _('UUID'),
    'TTL': _('TTL'),
    'Name': _('Name'),
    'Organization': _('Organization'),
    'Street': _('Street'),
    'City': _('City'),
    'State/Province': _('State/Province'),
    'Postal code': _('Postal code'),
    'Country': _('Country'),
    'Phone': _('Phone'),
    'Fax': _('Fax'),
    'Email': _('Email'),
    'Short URL': _('Short URL'),
    'Destination': _('Destination'),
    'Back half': _('Back half'),
    'Domain name': _('Domain name'),
    'Subdomain name': _('Subdomain name'),
    'Full name': _('Full name'),
    'WHOIS privacy': _('WHOIS privacy'),
    'Expires': _('Expires'),
    'Created': _('Created'),
    'Updated': _('Updated'),
    'Type': _('Type'),
    'Service': _('Service'),
    'Protocol': _('Protocol'),
    'Priority': _('Priority'),
    'Weight': _('Weight'),
    'Port': _('Port'),
    'Target': _('Target'),
    'Data': _('Data'),
    'Subdomain UUID': _('Subdomain UUID'),
    'Domain UUID': _('Domain UUID'),
    'Registrant contact UUID': _('Registrant contact UUID'),
    'Admin contact UUID': _('Admin contact UUID'),
    'Tech contact UUID': _('Tech contact UUID'),
    'Billing contact UUID': _('Billing contact UUID'),
    'On': _('On'),
    'Off': _('Off'),
    'Untitled': _('Untitled'),
    'Copy': _('Copy'),
    'Copied': _('Copied'),
    'Couldn’t copy': _('Couldn’t copy'),
    'Copy short URL': _('Copy short URL'),
    'Record details': _('Record details'),
    'Previous': _('Previous'),
    'Next': _('Next'),
    '{first}–{last} of {total}': _('{first}–{last} of {total}'),
    'Log in': _('Log in'),
    'Log in to see this page.': _('Log in to see this page.'),
    'Try again': _('Try again'),
    'This item doesn’t exist, or it isn’t yours.': _('This item doesn’t exist, or it isn’t yours.'),
    'This didn’t load. Try again in a moment.': _('This didn’t load. Try again in a moment.'),
    'This didn’t load. Check your connection.': _('This didn’t load. Check your connection.'),
}


def site_name(request: HttpRequest) -> dict[str, str]:
    return {
        'site_name': SITE_NAME,
        'site_domain_name': SITE_DOMAIN_NAME if SITE_DOMAIN_NAME else request.META.get('HTTP_HOST', 'example.com'),
    }


def remote_ip_address(request: HttpRequest) -> dict[str, str]:
    return {
        'remote_ip_address': get_remote_ip_address(request),
    }


def js_strings(request: HttpRequest) -> dict[str, dict]:
    return {
        'js_strings': JS_STRINGS,
    }
