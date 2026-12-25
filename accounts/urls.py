from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, include

from base.settings.common import SITE_NAME
from . import views

# These two views put the host name in `site_name`, which would replace ours in the page header.
site_context = {'site_name': SITE_NAME}

urlpatterns = [
    path('login/', LoginView.as_view(extra_context=site_context), name='login'),
    path('logout/', LogoutView.as_view(extra_context=site_context), name='logout'),
    path('', include('django.contrib.auth.urls')),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('profile/update/', views.ProfileUpdateView.as_view(), name='profile_update'),
    path('register/', views.RegisterView.as_view(), name='register'),
    path('unregister/', views.UnregisterView.as_view(), name='unregister'),
    path('email/validation/sent/', views.email_validation_sent, name='email_validation_sent'),
    path('oauth/', include('social_django.urls', namespace='social')),
]
