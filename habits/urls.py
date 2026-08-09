from django.urls import path

from habits.apps import HabitsConfig
from habits.views import (
    HabitListCreateView,
    HabitPublicListView,
    HabitRetrieveUpdateDestroyView,
)

app_name = HabitsConfig.name

urlpatterns = [
    path("", HabitListCreateView.as_view(), name="habit-list"),
    path("public/", HabitPublicListView.as_view(), name="habit-public-list"),
    path("<int:pk>/", HabitRetrieveUpdateDestroyView.as_view(), name="habit-detail"),
]
