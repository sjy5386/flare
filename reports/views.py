from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView

from .forms import ReportForm


class ReportCreateView(SuccessMessageMixin, CreateView):
    success_message = _('Thanks. Your report was submitted.')
    template_name = 'objects/object_form.html'
    form_class = ReportForm
    success_url = reverse_lazy('index')
    extra_context = {
        'title': _('Report abuse'),
        'description': _('Tell us about a subdomain or short URL that is being misused.'),
        'submit': _('Submit report'),
    }
