"""
URL configuration for talab project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app_infosite.urls')),
    path('batching/', include('app_batching.urls')),
    path('', include('app_authentication.urls')),
    path('', include('app_classes.urls')),
    path('reminders/', include('app_reminders.urls')),
    path('profile/', include('app_profile.urls')),
]

handler404 = 'app_infosite.views.maintenance_404'
handler500 = 'app_infosite.views.maintenance_500'
