#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <WiFiClient.h>
#include <DHT.h>

#define DHTPIN D2
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

const char* WIFI_SSID = "F";
const char* WIFI_PASSWORD = "frhbbn404";
const char* SERVER_URL = "http://172.20.10.4:8000/post/";

void setup() {
  Serial.begin(115200);
  dht.begin();

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connexion Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi connecte");
  Serial.println(WiFi.localIP());
}

void loop() {
  float temperature = dht.readTemperature();
  float humidity = dht.readHumidity();

  if (isnan(temperature) || isnan(humidity)) {
    Serial.println("Erreur lecture DHT11");
    delay(5000);
    return;
  }

  String json = "{\"temperature\":" + String(temperature, 1) +
                ",\"humidity\":" + String(humidity, 1) + "}";
  Serial.println("JSON envoye : " + json);

  if (WiFi.status() == WL_CONNECTED) {
    WiFiClient client;
    HTTPClient http;

    http.begin(client, SERVER_URL);
    http.addHeader("Content-Type", "application/json");

    int httpCode = http.POST(json);
    Serial.print("Code HTTP : ");
    Serial.println(httpCode);

    if (httpCode > 0) {
      Serial.println("Reponse : " + http.getString());
    } else {
      Serial.println("Erreur connexion : " + http.errorToString(httpCode));
    }
    http.end();
  } else {
    Serial.println("Wi-Fi deconnecte");
  }

  delay(10000);
}