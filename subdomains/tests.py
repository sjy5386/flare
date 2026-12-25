import datetime

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Subdomain
from .validators import validate_domain_name


def get_mock_subdomains(count: int = 1, **kwargs) -> list[Subdomain]:
    return [Subdomain.objects.create(**kwargs) for _ in range(count)]


class SubdomainTest(TestCase):
    def test_validate_subdomain_name(self):
        success_values = (
            'helloworld', 'hello-world', 'helloworld1',
        )
        failure_values = (
            'helloworld-', 'Hello, world!', '안녕세상',
        )
        for value in success_values:
            validate_domain_name(value)
        with self.assertRaises(ValidationError):
            for value in failure_values:
                validate_domain_name(value)


class SubdomainPageTest(TestCase):
    def setUp(self) -> None:
        from accounts.tests import get_mock_users
        from contacts.tests import get_mock_contacts
        from domains.tests import get_mock_domains

        self.user = get_mock_users(username='alice', password='test', email='alice@example.com')[0]
        contact = {
            'user': self.user, 'street': '1 Example St', 'city': 'Seoul', 'state_province': 'Seoul',
            'postal_code': '04524', 'country': 'KR', 'phone': '+82.25550100', 'email': 'alice@example.com',
        }
        self.contact = get_mock_contacts(name='Alice', **contact)[0]
        self.other_contact = get_mock_contacts(name='Bob', **contact)[0]
        self.domain = get_mock_domains(name='example.com', user=self.user, dns_record_provider='VULTR')[0]
        self.subdomain = get_mock_subdomains(
            user=self.user, name='blog', domain=self.domain, expiry=timezone.now() + datetime.timedelta(days=5),
            registrant=self.contact, admin=self.contact, tech=self.contact, billing=self.contact,
        )[0]
        self.client.force_login(self.user, 'django.contrib.auth.backends.ModelBackend')

    def test_dashboard_shows_counts_and_expiring_subdomain(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(1, response.context['subdomain_count'])
        self.assertEqual(2, response.context['contact_count'])
        self.assertContains(response, 'Renew by')

    def test_update_prefills_and_saves_contacts(self):
        url = reverse('subdomains:update', kwargs={'id': self.subdomain.uuid})
        form = self.client.get(url).context['form']
        self.assertEqual(self.contact.id, form['registrant'].initial)
        roles = dict.fromkeys(('registrant', 'admin', 'tech', 'billing'), self.other_contact.id)
        response = self.client.post(url, {'name': 'blog', 'domain': self.domain.id, **roles})
        self.assertRedirects(response, reverse('subdomains:list'))
        self.subdomain.refresh_from_db()
        self.assertEqual(self.other_contact, self.subdomain.registrant)
        self.assertFalse(self.subdomain.expires_soon())

    def test_search_marks_availability(self):
        response = self.client.get(reverse('subdomains:search'), {'q': 'blog'})
        self.assertContains(response, 'tag">Unavailable')
        response = self.client.get(reverse('subdomains:search'), {'q': 'unused'})
        self.assertContains(response, 'tag tag-ok">Available')

    def test_contact_in_use_is_not_deleted(self):
        response = self.client.post(reverse('contacts:delete', kwargs={'id': self.contact.uuid}), follow=True)
        self.assertContains(response, 'still used by a subdomain')

    def test_dns_record_with_wrong_name_shows_form_error(self):
        response = self.client.post(reverse('dns_records:create', kwargs={'subdomain_id': self.subdomain.uuid}), {
            'name': 'other', 'ttl': 3600, 'type': 'A', 'target': '203.0.113.10',
        })
        self.assertFormError(response.context['form'], 'name', 'The name must end with blog.')
