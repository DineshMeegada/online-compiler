
# from importlib.resources import path
from submit.views import submit
from django.urls import path

urlpatterns = [
    path("", submit, name="submit"),
]