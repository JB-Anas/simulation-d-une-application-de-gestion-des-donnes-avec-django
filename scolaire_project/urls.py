from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('django-admin/', admin.site.urls),  # Avoid naming conflict with our dashboard_admin
    path('', include('gestion_scolaire.urls')),
]
