from django.urls import include, path
from . import views

from django.conf import settings
from django.conf.urls.static import static

from .views import test
from .views import api
from django.views.generic import TemplateView


urlpatterns = [
        path(
                "tama/",
                include(
                        [
                                # path('completeestimate/', views.CompleteEstimateView.as_view(), name='complete_estimate'),
                                # テスト用
                                path("test/", views.testView.as_view(), name="test"),
                        ]
                ),
        ),

        path(
                "tama/api/",
                include(
                        [
                                 # path('coupon/', views.CouponGetAPIView.as_view()),
                        ]
                ),
        ),
]

if settings.DEBUG:
        urlpatterns += [
                path(
                        "tama/test_template/",
                        TemplateView.as_view(template_name="test/test_template.html"),
                        name="test-template",
                ),
        ]
