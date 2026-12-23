from django.shortcuts import render

# Create your views here.


def index(request):
    return render(request, 'app_infosite/index.html')


def meettheteam(request):
    return render(request, 'app_infosite/meet-the-team.html')


def faqs(request):
    return render(request, 'app_infosite/faqs.html')


def about_talab(request):
    context = {}
    if request.user.is_authenticated:
        context['enlist_redirect'] = '/enlist'
    else:
        context['enlist_redirect'] = '/login'

    return render(request, 'app_infosite/about-talab.html', context)


def theme(request):
    context = {}
    if request.user.is_authenticated:
        context['enlist_redirect'] = '/enlist'
    else:
        context['enlist_redirect'] = '/login'

    return render(request, 'app_infosite/theme.html', context)

def maintenance_404(request, exception):
    return render(request, 'app_infosite/dev-mode.html', status=404)

def maintenance_500(request):
    return render(request, 'app_infosite/dev-mode.html', status=500)
