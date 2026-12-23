from django.urls import path
from app_authentication import views

urlpatterns = [
    path(
        'login/',
        views.redirect_to_google_login,
        name='login',
    ),
    path(
        'logout/',
        views.user_logout,
        name='logout',
    ),
    path(
        'change_pass/',
        views.StudentPasswordChangeView.as_view(),
        name='change-password',
    ),
    path('google-login/', views.google_login, name='google_login'),
    path('oauth2callback/', views.oauth2callback, name='oauth2callback'),
]
