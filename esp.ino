#include <WiFi.h>
#include <HTTPClient.h>
const char* ssid = "AerkKungCNX";
const char* password = "lalalalal";
const char* serverUrl = "http://192.168.100.62:5000/trigger"; //main_controller.py server address
//const char* device_id = "A1"; //ESP A1 B2 C3 testcon3
const char* device_id = "A1";
const int SENSOR_PIN = 34;
int lastSensorState = HIGH; //high is not triggered
void setup() {
  Serial.begin(115200);
  pinMode(SENSOR_PIN, INPUT_PULLUP);
  WiFi.begin(ssid, password);
  Serial.print("Trying to connect to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nConnected! Waiting for sensor trigger or manual command...");
}
void loop() {
  int currentSensorState = digitalRead(SENSOR_PIN);
  if (currentSensorState == LOW && lastSensorState == HIGH) {
    sendcommand();
    delay(200);
  }
  lastSensorState = currentSensorState;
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