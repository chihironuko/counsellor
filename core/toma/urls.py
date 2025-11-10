from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView
from django.urls import include, path
from django.views.generic import TemplateView

from . import views
from .views import api  # noqa: F401  (keeps package initialisation for API views)
from .views import test  # noqa: F401  (keeps test view import path alive)
from .views import toma  # noqa: F401  (future toma views namespace)


urlpatterns = [
        path(
                "toma/",
                include(
                        [
                                # path('completeestimate/', views.CompleteEstimateView.as_view(), name='complete_estimate'),
                                # チE��ト用
                                path("test/", views.testView.as_view(), name="test"),
                                path("top/", views.DashboardView.as_view(), name="top"),
                                path("login/", views.LoginView.as_view(), name="login"),
                                path(
                                        "logout/",
                                        LogoutView.as_view(next_page="/toma/login/?logged_out=1"),
                                        name="logout",
                                ),
                        ]
                ),
        ),
        path(
                "api/",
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
                        "test/test_template/",
                        TemplateView.as_view(template_name="test/test_template.html"),
                        name="test-template",
                ),
        ]
