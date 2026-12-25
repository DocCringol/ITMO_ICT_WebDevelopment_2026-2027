from django.urls import path

from . import views

urlpatterns = [
    path('clubs/', views.ClubListCreateView.as_view()),
    path('clubs/<int:pk>/', views.ClubDetailView.as_view()),
    path('climbers/', views.ClimberListCreateView.as_view()),
    path('climbers/<int:pk>/', views.ClimberDetailView.as_view()),
    path('mountains/', views.MountainListCreateView.as_view()),
    path('mountains/<int:pk>/', views.MountainDetailView.as_view()),
    path('routes/', views.RouteListCreateView.as_view()),
    path('routes/<int:pk>/', views.RouteDetailView.as_view()),
    path('sections/', views.SectionListCreateView.as_view()),
    path('sections/<int:pk>/', views.SectionDetailView.as_view()),
    path('ascents/', views.AscentListCreateView.as_view()),
    path('ascents/<int:pk>/', views.AscentDetailView.as_view()),
    path('ascents/<int:pk>/complete/', views.AscentCompleteView.as_view()),
    path('participants/', views.ParticipantListCreateView.as_view()),
    path('participants/<int:pk>/', views.ParticipantDetailView.as_view()),

    path('analytics/climbers-in-period/', views.ClimbersInPeriodView.as_view()),
    path('analytics/ascents-in-period/', views.AscentsInPeriodView.as_view()),
    path('analytics/climbers-per-mountain/', views.ClimbersPerMountainView.as_view()),
    path('analytics/mountains-without-ascents/', views.MountainsWithoutAscentsView.as_view()),
    path('analytics/climber-mountain-ascents/', views.ClimberMountainAscentsView.as_view()),
    path('reports/mountains/', views.MountainReportView.as_view()),
]
