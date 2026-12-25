from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import RestrictedError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.translation import gettext, gettext_lazy as _
from django.views.generic import CreateView, UpdateView, DeleteView

from base.views.generic import RestListView, RestDetailView
from .forms import ContactForm
from .models import Contact


@method_decorator(login_required, name='dispatch')
class ContactListView(RestListView):
    title = _('Contacts')
    url = '/api/contacts/'
    description = _('Every subdomain needs a contact for its WHOIS record.')
    empty = _('No contacts yet. Create one before you create a subdomain.')
    columns = ('name', 'organization', 'email', 'phone', 'country')


@method_decorator(login_required, name='dispatch')
class ContactCreateView(SuccessMessageMixin, CreateView):
    success_message = _('%(name)s was added to your contacts.')
    template_name = 'objects/object_form.html'
    form_class = ContactForm
    success_url = reverse_lazy('contacts:list')
    extra_context = {
        'title': _('Create a contact'),
        'submit': _('Create contact'),
    }

    def form_valid(self, form):
        contact = form.save(commit=False)
        contact.user = self.request.user
        contact.save()
        return super(ContactCreateView, self).form_valid(form)


@method_decorator(login_required, name='dispatch')
class ContactDetailView(RestDetailView):
    title = _('Contact detail')

    def get_url(self) -> str:
        object_id = self.kwargs['id']
        return f'/api/contacts/{object_id}/'


@method_decorator(login_required, name='dispatch')
class ContactUpdateView(SuccessMessageMixin, UpdateView):
    success_message = _('%(name)s was saved.')
    template_name = 'objects/object_form.html'
    form_class = ContactForm
    success_url = reverse_lazy('contacts:list')
    extra_context = {
        'title': _('Edit contact'),
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Contact, uuid=self.kwargs['id'], user=self.request.user)


@method_decorator(login_required, name='dispatch')
class ContactDeleteView(SuccessMessageMixin, DeleteView):
    success_message = _('The contact was deleted.')
    template_name = 'objects/object_confirm_delete.html'
    success_url = reverse_lazy('contacts:list')
    extra_context = {
        'title': _('Delete a contact'),
    }

    def get_object(self, queryset=None):
        return get_object_or_404(Contact, uuid=self.kwargs['id'], user=self.request.user)

    def form_valid(self, form):
        try:
            return super(ContactDeleteView, self).form_valid(form)
        except RestrictedError:
            messages.error(self.request, gettext(
                '%(name)s is still used by a subdomain, so it can’t be deleted.') % {'name': self.object})
            return redirect('contacts:list')
