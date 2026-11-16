from django.urls import path

from .views import latest, list_page
from .api import Dlist, Dhtviews
urlpatterns = [
    path("list/", Dlist, name="dht-list"),
    path("table/", list_page, name="dht-table"), 
    path("post/", Dhtviews.as_view(), name="dht-create"),
    path("latest/", latest, name="dht-latest"),
]