from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import ReportForm


class ReportCreateView(SuccessMessageMixin, CreateView):
    success_message = 'Thanks. Your report was submitted.'
    template_name = 'objects/object_form.html'
    form_class = ReportForm
    success_url = reverse_lazy('index')
    extra_context = {
        'title': 'Report abuse',
        'description': 'Tell us about a subdomain or short URL that is being misused.',
        'submit': 'Submit report',
    }
