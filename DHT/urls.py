from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .api import Dhtviews, Dlist
from .views import (add_note, agent, home, latest, list_page, saisie, manager, update_alert)

urlpatterns = [
    path("", home, name="home"),
    path("login/", LoginView.as_view(template_name="DHT/login.html", redirect_authenticated_user=True), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),          # POST only
    path("manager/", manager, name="manager"),                     # admin
    path("agent/", agent, name="agent"),                           # agents
    path("notes/add/", add_note, name="note-add"),
    path("alerts/<int:pk>/update/", update_alert, name="alert-update"),
    # existing
    path("list/", Dlist, name="dht-list"),
    path("table/", list_page, name="dht-table"),
    path("post/", Dhtviews.as_view(), name="dht-create"),          # detector (kept open)
    path("latest/", latest, name="dht-latest"),
    path("saisie/", saisie, name="saisie")
]
