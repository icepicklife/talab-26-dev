from django.contrib.auth import logout
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from .forms import CustomAuthForm, CustomChangePassForm

import requests

from app_classes.models import Student
from django.conf import settings
from django.shortcuts import redirect
from google.oauth2 import id_token
from google_auth_oauthlib.flow import Flow
from google.auth.transport import requests as google_requests
from django.contrib.auth import login, get_user_model


def google_login(request):
    """
    Function that redirects the user to the Google login screen
    """
    flow = Flow.from_client_secrets_file(
        'json/client_secret.json',
        scopes=[
            'https://www.googleapis.com/auth/userinfo.email',
            'openid',
            'https://www.googleapis.com/auth/userinfo.profile',
        ],
        autogenerate_code_verifier=True,
        redirect_uri=request.build_absolute_uri('/oauth2callback/')
    )

    authorization_url, state = flow.authorization_url(
        access_type='offline', include_granted_scopes='true'
    )
    request.session['code_verifier'] = flow.code_verifier
    request.session['state'] = state
    return redirect(authorization_url)


def oauth2callback(request):
    """
    Function that performs the Google OAuth callback and performs user login
    """
    state = request.session.get('state')

    flow = Flow.from_client_secrets_file(
        'json/client_secret.json',
        scopes=[
            'https://www.googleapis.com/auth/userinfo.email',
            'openid',
            'https://www.googleapis.com/auth/userinfo.profile',
        ],
        state=state,
        code_verifier=request.session.get('code_verifier'),
        redirect_uri=request.build_absolute_uri('/oauth2callback/')
    )
    print(request.build_absolute_uri())

    flow.fetch_token(authorization_response=request.build_absolute_uri())

    # Get the user's profile info
    credentials = flow.credentials
    request_session = requests.session()
    token_request = google_requests.Request(session=request_session)
    id_info = id_token.verify_oauth2_token(
        id_token=credentials._id_token,
        request=token_request,
        audience=settings.GOOGLE_CLIENT_ID,
    )

    email = id_info['email']
    user_model = get_user_model()
    try:
        student = Student.objects.get(email=email)
        login(request, student)
    except user_model.DoesNotExist:
        print("No user")

    return redirect('/')


class StudentLoginView(LoginView):
    """
    # This view class is responsible for handling the login page and authentication.
    """

    template_name = 'app_authentication/login.html'
    authentication_form = CustomAuthForm

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('enlistment-summary')
        return super(StudentLoginView, self).dispatch(request, *args, **kwargs)


class StudentPasswordChangeView(PasswordChangeView):
    """
    # This view class is responsible for handling the change password page.
    """

    template_name = 'app_authentication/change_password.html'
    form_class = CustomChangePassForm
    success_url = reverse_lazy('enlistment-summary')


def profile_view(request):
    """
    # For testing only, remove in production.
    """
    return render(
        request,
        'app_authentication/test_details.html',
        {'user': request.user},
    )


@login_required
def user_logout(request):
    """
    Function that performs the logout functionality
    """
    logout(request)
    return redirect('/')


def redirect_to_google_login(request):
    """
    Function that redirects to the Google authentication screen
    """
    return redirect('/google-login')
