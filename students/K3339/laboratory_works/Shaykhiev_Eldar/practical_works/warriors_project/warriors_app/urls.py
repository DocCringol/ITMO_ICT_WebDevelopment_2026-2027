from django.urls import path

from .views import (SkillAPIView, WarriorDeleteAPIView, WarriorDetailAPIView,
                    WarriorProfessionListAPIView, WarriorSkillListAPIView, WarriorUpdateAPIView)

app_name = 'warriors_app'

urlpatterns = [
    path('skills/', SkillAPIView.as_view()),
    path('warriors/professions/', WarriorProfessionListAPIView.as_view()),
    path('warriors/skills/', WarriorSkillListAPIView.as_view()),
    path('warrior/<int:pk>/', WarriorDetailAPIView.as_view()),
    path('warrior/<int:pk>/delete/', WarriorDeleteAPIView.as_view()),
    path('warrior/<int:pk>/update/', WarriorUpdateAPIView.as_view()),
]
