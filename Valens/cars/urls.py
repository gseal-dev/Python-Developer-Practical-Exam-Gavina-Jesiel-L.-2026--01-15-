from django.urls import path
from . import views

urlpatterns = [
    path("", views.car_list, name="car_list"),
    path("create/", views.car_create, name="car_create"),
    path("<int:pk>/delete/", views.car_delete, name="car_delete"),
    path("<int:pk>/move-before/", views.car_move_before, name="car_move_before"),
    path("<int:pk>/move-after/", views.car_move_after, name="car_move_after"),  # <-- Add this line
]