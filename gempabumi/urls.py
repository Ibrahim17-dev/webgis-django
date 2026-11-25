from django.urls import path

from . import views

app_name = "gempabumi"

urlpatterns = [
    path("", views.gempaterkini, name="gempaterkini"),
]
