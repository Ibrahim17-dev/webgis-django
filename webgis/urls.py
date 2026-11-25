from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("petadua/", views.petadua, name="petadua"),
]
