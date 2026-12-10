from rest_framework import serializers
from .models import Dht11


class DHT11serialize(serializers.ModelSerializer):
    class Meta:
        model = Dht11
        fields = ["id", "temperature", "humidity", "date"]
        read_only_fields = ["id", "date"]

    def validate_temperature(self, value):
        # Plage large pour accepter le DHT11 (0-50 °C) avec marge
        if not -40 <= value <= 80:
            raise serializers.ValidationError("Température hors plage (-40 à 80 °C).")
        return value

    def validate_humidity(self, value):
        if not 0 <= value <= 100:
            raise serializers.ValidationError("Humidité hors plage (0 à 100 %).")
        return value
