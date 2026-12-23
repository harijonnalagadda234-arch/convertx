from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("tools/", views.tool_list, name="tool_list"),
    path("tool/<slug:slug>/", views.tool_page, name="tool_page"),
    path("process/<slug:slug>/", views.process_file, name="process_file"),
    path("download/<str:token>/", views.download_file, name="download_file"),
]
