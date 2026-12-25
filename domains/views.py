from django.utils.translation import gettext_lazy as _

from base.views.generic import RestListView


class DomainListView(RestListView):
    title = _('Domains')
    url = '/api/domains/'
    description = _('You can create subdomains and short URLs on these domains.')
    empty = _('No domains are available right now.')
    columns = ('name', 'created_at')
    create = False
    detail = False
