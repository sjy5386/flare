from django.utils.translation import gettext_lazy as _
from django.views.generic import TemplateView


class RestView(TemplateView):
    title: str = ''
    url: str = ''

    def get_title(self) -> str:
        return self.title

    def get_url(self) -> str:
        return self.url

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'title': self.get_title(),
            'url': self.get_url(),
        })
        return context


class RestListView(RestView):
    template_name = 'objects/object_list.html'
    create: bool = True
    detail: bool = True
    description: str = ''
    empty: str = _('Nothing here yet.')
    columns: tuple[str, ...] = ()  # API fields to show; all of them if empty

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'create': self.create,
            'detail': self.detail,
            'description': self.description,
            'empty': self.empty,
            'columns': self.columns,
        })
        return context


class RestDetailView(RestView):
    template_name = 'objects/object_detail.html'
    update = True
    delete = True

    def get_links(self) -> list[dict[str, str]]:
        return []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'update': self.update,
            'delete': self.delete,
            'links': self.get_links(),
        })
        return context
