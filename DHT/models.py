from django.conf import settings
from django.db import models


class Dht11(models.Model):
    temp = models.FloatField(null=True)
    hum = models.FloatField(null=True)
    dt = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return f"{self.temp} °C / {self.hum} %"


class Profile(models.Model):
    ROLES = [("admin", "Administrateur"), ("agent", "Agent")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=10, choices=ROLES, default="agent")

    def __str__(self):
        return f"{self.user} ({self.role})"


class Alert(models.Model):
    SEVERITY = [("warning", "Avertissement"), ("critical", "Critique")]
    STATUS = [("open", "Ouverte"), ("acknowledged", "Prise en charge"), ("resolved", "Résolue")]
    reading = models.OneToOneField(Dht11, on_delete=models.CASCADE, related_name="alert")
    severity = models.CharField(max_length=10, choices=SEVERITY, default="warning")
    status = models.CharField(max_length=15, choices=STATUS, default="open")
    agent = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                              on_delete=models.SET_NULL, related_name="alerts")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Note(models.Model):
    """Append-only: no edit/delete view exists, so notes are read-only once posted."""
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notes")
    alert = models.ForeignKey(Alert, null=True, blank=True, on_delete=models.SET_NULL, related_name="notes")
    text = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
