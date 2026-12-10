from django.contrib import admin
from . import models

admin.site.register(models.Dht11)
admin.site.register(models.Profile)
admin.site.register(models.Alert)
admin.site.register(models.Note)
