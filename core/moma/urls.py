from django.urls import include, path
from . import views

from django.conf import settings
from django.conf.urls.static import static

from .views import test
from .views import api
from .views import moma
from django.views.generic import TemplateView
from django.contrib.auth.views import LogoutView


urlpatterns = [
        path(
                "moma/",
                include(
                        [
                                # path('completeestimate/', views.CompleteEstimateView.as_view(), name='complete_estimate'),
                                # テスト用
                                path("test/", views.testView.as_view(), name="test"),
                                path("top/", views.topView.as_view(), name="top"),
                                path("transactions/", views.TransactionListView.as_view(), name="transaction_list"),
                                path("transactions/<int:pk>/", views.TransactionDetailView.as_view(), name="transaction_detail"),
                                path("transactions/<int:pk>/edit/", views.TransactionUpdateView.as_view(), name="transaction_update"),
                                path("transactions/new/", views.TransactionCreateView.as_view(), name="transaction_create"),
                                path("categories/", views.TransactionCategoryListView.as_view(), name="transaction_category_list"),
                                path("categories/new/", views.TransactionCategoryCreateView.as_view(), name="transaction_category_create"),
                                path("subscriptions/new/", views.SubscriptionCreateView.as_view(), name="subscription_create"),
                                path("subscriptions/", views.SubscriptionListView.as_view(), name="subscription_list"),
                                path("wallets/new/", views.WalletCreateView.as_view(), name="wallet_create"),
                                path("wallets/", views.WalletListView.as_view(), name="wallet_list"),
                                path("login/", views.LoginView.as_view(), name="login"),
                                path("logout/", LogoutView.as_view(next_page="/moma/login/?logged_out=1"), name="logout"),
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
