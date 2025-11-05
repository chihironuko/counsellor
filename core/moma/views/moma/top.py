from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin

# Create your views here.
class topView(LoginRequiredMixin, TemplateView):
        login_url = None  # use settings.LOGIN_URL
        template_name = "moma/top.html"
