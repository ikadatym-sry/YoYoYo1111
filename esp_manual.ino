#include <WiFi.h>
#include <HTTPClient.h>
const char* ssid = "Sunrobot_2.4G";
const char* password = "Sunrobot12345";
const char* serverUrl = "http://192.168.100.62:5000/trigger"; //main_controller.py server address
const char* device_id = "testcon3"; //A1 B2 C3 testcon3
void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  Serial.print("Trying to connect to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected! Waiting for manual 'Holyshit' command...");
}
void loop() {
  if (Serial.available()) {
    String msg = Serial.readStringUntil('\n');
    msg.trim();
    if (msg == "Holyshit") {
      sendcommand();
    }
  }
}
void sendcommand() {
  Serial.println("manual trigger activated. sending signal to server");
  
  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/x-www-form-urlencoded");
    String postData = "device_id=" + String(device_id);
    int httpResponseCode = http.POST(postData);
    Serial.print("Sent trigger for device: ");
    Serial.println(device_id);
    Serial.print("Server response: ");
    Serial.println(httpResponseCode);
    if (httpResponseCode == -1) {
      Serial.print("HTTPClient error: ");
      Serial.println(http.errorToString(httpResponseCode));
    }
    http.end();
  } else {
    Serial.println("WiFi not connected!");
  }
}