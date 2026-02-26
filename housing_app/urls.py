from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("create/", views.create_warning, name="create_warning"),
    path("delete/<int:warning_id>/", views.delete_warning, name="delete_warning"),
]
