from base.views.generic import RestListView


class DomainListView(RestListView):
    title = 'Domains'
    url = '/api/domains/'
    description = 'You can create subdomains and short URLs on these domains.'
    empty = 'No domains are available right now.'
    columns = ('name', 'created_at')
    create = False
    detail = False
