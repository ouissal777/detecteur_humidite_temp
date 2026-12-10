import logging

import telebot
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Alert, Dht11
from .serializers import DHT11serialize

log = logging.getLogger(__name__)


@api_view(["GET"])
def Dlist(request):
    return Response({"data": DHT11serialize(Dht11.objects.all(), many=True).data})


def severity_for(temp):
    if temp is None:
        return None
    if temp >= getattr(settings, "TEMP_CRITICAL", 30):
        return "critical"
    if temp > getattr(settings, "TEMP_WARNING", 25):
        return "warning"
    return None


class Dhtviews(generics.CreateAPIView):
    """Endpoint called by the detector (ESP etc.)."""
    queryset = Dht11.objects.all()
    serializer_class = DHT11serialize

    def perform_create(self, serializer):
        reading = serializer.save()
        severity = severity_for(reading.temp)
        if not severity:
            return
        Alert.objects.create(reading=reading, severity=severity)
        message = f"Alerte ! Temperature = {reading.temp} °C"
        # A failing mail/Telegram must not make the detector's POST fail.
        try:
            send_mail("Alerte Temperature", message, settings.EMAIL_SENDER,
                      [settings.DESTINATAIRE], fail_silently=False)
        except Exception:
            log.exception("Email alert failed")
        try:
            telebot.TeleBot(settings.TELEGRAM_TOKEN).send_message(settings.TELEGRAM_CHAT_ID, message)
        except Exception:
            log.exception("Telegram alert failed")
