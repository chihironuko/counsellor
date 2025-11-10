from django.views.generic import TemplateView

# Create your views here.
class testView(TemplateView):
        template_name = "test/test_template.html"