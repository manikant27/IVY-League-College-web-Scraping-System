from django.urls import path
from core import views

urlpatterns = [
    path('',views.home,name='home'),
    path('universities/',               views.universities,      name='universities'),
    path('opportunities/',              views.opportunities,     name='opportunities'),
    path('analytics/',                  views.analytics,         name='analytics'),
    path('logs/',                       views.logs,              name='logs'),

    path('check/<int:university_id>/',  views.check_now,         name='check_now'),
    path('check-all/',                  views.check_all_now,     name='check_all_now'),

    path('api/opportunities/',          views.api_opportunities, name='api_opportunities'),

    path('mark-seen/<int:opportunity_id>/', views.mark_seen,     name='mark_seen'),
]
