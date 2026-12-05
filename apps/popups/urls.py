"""CuraSuite — Lead popup URLs."""
from django.urls import path

from . import views

app_name = "popups"

urlpatterns = [
    path("submit/", views.submit, name="submit"),
]
