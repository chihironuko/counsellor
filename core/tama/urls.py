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
                                path("top/", views.TamaTopView.as_view(), name="tama_top"),
                                path("week/", views.TamaWeekView.as_view(), name="tama_week"),
                                path("calendar/", views.ScheduleCalendarView.as_view(), name="tama_calendar"),
                                path(
                                        "calendar/<int:year>/<int:month>/<int:day>/",
                                        views.ScheduleDayDetailView.as_view(),
                                        name="tama_calendar_day",
                                ),
                                path(
                                        "categories/",
                                        views.ScheduleCategoryManageView.as_view(),
                                        name="tama_category_create",
                                ),
                                path(
                                        "schedule/new/",
                                        views.ScheduleCreateView.as_view(),
                                        name="tama_schedule_create",
                                ),
                                path(
                                        "schedule/<int:pk>/edit/",
                                        views.ScheduleUpdateView.as_view(),
                                        name="tama_schedule_edit",
                                ),
                                path(
                                        "schedule/<int:pk>/delete/",
                                        views.ScheduleDeleteView.as_view(),
                                        name="tama_schedule_delete",
                                ),
                        ]
                ),
        ),

        path(
                "tama/api/",
                include(
                        [
                                 # path('coupon/', views.CouponGetAPIView.as_view()),
                                path("schedule/move/", views.ScheduleMoveView.as_view(), name="tama_schedule_move"),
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
