from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(pattern_name='dashboard', permanent=False)),
    path('', include('accounts.urls')),
    path('requests/', include('internships.urls')),
    path('', include('internships.api_urls')),          # Lab 06: /api/v1/internships/
    path('api-auth/', include('rest_framework.urls')),  # DRF Browsable API login
]
