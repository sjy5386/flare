import os

from django.core.cache import cache
from django.http import HttpRequest, HttpResponse, Http404
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import cache_page
from django.views.decorators.http import require_GET

from ..geoip import MaxMindGeoIpWebServicesClient
from ..http import get_remote_ip_address, is_private_ip_address
from ..settings import BASE_DIR
from contacts.models import Contact
from domains.models import Domain
from shorturls.models import ShortUrl
from subdomains.models import Subdomain


@require_GET
def index(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        subdomains = Subdomain.objects.filter(user=request.user)
        now = timezone.now()
        # Expired subdomains stay around, so list them last or they would hide the ones about to expire.
        expiring_first = [
            *subdomains.filter(expiry__gte=now).select_related('domain').order_by('expiry')[:5],
            *subdomains.filter(expiry__lt=now).select_related('domain').order_by('-expiry')[:5],
        ][:5]
        context = {
            'subdomains': expiring_first,
            'subdomain_count': subdomains.count(),
            'contact_count': Contact.objects.filter(user=request.user).count(),
            'short_url_count': ShortUrl.objects.filter(user=request.user).count(),
        }
    else:
        context = {
            'domains': Domain.objects.filter(is_active=True).order_by('name')[:5],
        }
    return render(request, 'index.html', context)


@cache_page(86400)
@require_GET
def favicon_ico(request: HttpRequest) -> HttpResponse:
    filename = BASE_DIR / 'favicon.ico'
    if not os.path.isfile(filename):
        raise Http404('The favicon.ico file cannot be found.')
    f = open(filename, 'rb')
    content = f.read()
    f.close()
    return HttpResponse(content, content_type='image/x-icon')


@cache_page(86400)
@require_GET
def robots_txt(request: HttpRequest) -> HttpResponse:
    filename = BASE_DIR / 'robots.txt'
    if not os.path.isfile(filename):
        raise Http404('The robot.txt file cannot be found.')
    f = open(filename, 'r')
    content = f.read()
    f.close()
    return HttpResponse(content, content_type='text/plain')


@require_GET
def what_is_my_ip_address(request: HttpRequest) -> HttpResponse:
    ip_address = get_remote_ip_address(request)
    info = {}
    if not is_private_ip_address(ip_address):
        cache_key = 'ip_address:' + ip_address
        cache_value = cache.get(cache_key)
        if cache_value:
            info = cache_value
        else:
            client = MaxMindGeoIpWebServicesClient()
            info = client.lookup(ip_address)
            cache.set(cache_key, info, timeout=86400)
    return render(request, 'what_is_my_ip_address.html', {
        'info': info,
    })
