#include <Arduino.h>
#include <DHTesp.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <ESP32Servo.h>

#define DHT_PIN        15
#define ONE_WIRE_PIN    4
#define GAS_AO_PIN     34
#define GAS_DO_PIN     35
#define DISTRESS_PIN   13

#define BUZZER_PIN     27
#define ALARM_LED_PIN   2
#define FAN_LED_PIN    26
#define SERVO_PIN      18

DHTesp dht;
OneWire oneWire(ONE_WIRE_PIN);
DallasTemperature ds18b20(&oneWire);
Servo ventServo;

const float TEMP_HIGH_C = 38.0;
const float HUM_HIGH_PCT = 70.0;
const float SKIN_HIGH_C = 37.5;
const int GAS_RAW_HIGH = 3000;

unsigned long sampleNo = 0;

void safeState() {
  digitalWrite(ALARM_LED_PIN, LOW);
  digitalWrite(FAN_LED_PIN, LOW);
  noTone(BUZZER_PIN);
  ventServo.write(15);
}

void alertState() {
  digitalWrite(ALARM_LED_PIN, HIGH);
  digitalWrite(FAN_LED_PIN, HIGH);
  tone(BUZZER_PIN, 2200, 150);
  ventServo.write(120);
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  pinMode(GAS_AO_PIN, INPUT);
  pinMode(GAS_DO_PIN, INPUT);
  pinMode(DISTRESS_PIN, INPUT_PULLUP);

  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(ALARM_LED_PIN, OUTPUT);
  pinMode(FAN_LED_PIN, OUTPUT);

  dht.setup(DHT_PIN, DHTesp::DHT22);
  ds18b20.begin();

  ventServo.attach(SERVO_PIN, 500, 2400);
  safeState();

  Serial.println("=======================================");
  Serial.println(" Neonatal Incubator Fog Node - BOOT OK ");
  Serial.println("=======================================");
}

void loop() {
  sampleNo++;

  TempAndHumidity dhtData = dht.getTempAndHumidity();
  ds18b20.requestTemperatures();
  float skinTemp = ds18b20.getTempCByIndex(0);

  int gasRaw = analogRead(GAS_AO_PIN);
  int gasDo = digitalRead(GAS_DO_PIN);
  int distressRaw = digitalRead(DISTRESS_PIN);

  bool dhtOk = !isnan(dhtData.temperature) && !isnan(dhtData.humidity);
  bool skinOk = (skinTemp > -50.0 && skinTemp < 125.0);

  bool tempHigh = dhtOk && dhtData.temperature > TEMP_HIGH_C;
  bool humHigh = dhtOk && dhtData.humidity > HUM_HIGH_PCT;
  bool skinHigh = skinOk && skinTemp > SKIN_HIGH_C;
  bool gasHigh = gasRaw > GAS_RAW_HIGH;
  bool distress = (distressRaw == LOW);

  bool alert = tempHigh || humHigh || skinHigh || gasHigh || distress;

  if (alert) alertState();
  else safeState();

  Serial.println();
  Serial.print("Sample #");
  Serial.println(sampleNo);

  Serial.print("DHT22 Temp: ");
  if (dhtOk) Serial.print(dhtData.temperature); else Serial.print("ERR");
  Serial.print(" C | Humidity: ");
  if (dhtOk) Serial.print(dhtData.humidity); else Serial.print("ERR");
  Serial.println(" %");

  Serial.print("DS18B20 Skin Temp: ");
  if (skinOk) Serial.print(skinTemp); else Serial.print("ERR");
  Serial.println(" C");

  Serial.print("Gas AO: ");
  Serial.print(gasRaw);
  Serial.print(" | Gas DO: ");
  Serial.println(gasDo == LOW ? "ALERT(LOW)" : "OK(HIGH)");

  Serial.print("Distress Button: ");
  Serial.println(distress ? "PRESSED" : "RELEASED");

  Serial.print("Status: ");
  Serial.println(alert ? "ALERT" : "SAFE");

  Serial.print("Reason: ");
  if (!alert) {
    Serial.println("NONE");
  } else {
    bool first = true;
    if (tempHigh) { Serial.print("TEMP"); first = false; }
    if (humHigh) { if (!first) Serial.print(", "); Serial.print("HUMIDITY"); first = false; }
    if (skinHigh) { if (!first) Serial.print(", "); Serial.print("SKIN"); first = false; }
    if (gasHigh)  { if (!first) Serial.print(", "); Serial.print("GAS"); first = false; }
    if (distress) { if (!first) Serial.print(", "); Serial.print("DISTRESS"); }
    Serial.println();
  }

  Serial.print("Actuators -> AlarmLED=");
  Serial.print(alert ? "ON" : "OFF");
  Serial.print(" FanLED=");
  Serial.print(alert ? "ON" : "OFF");
  Serial.print(" Buzzer=");
  Serial.print(alert ? "ON" : "OFF");
  Serial.print(" Servo=");
  Serial.println(alert ? "120" : "15");

  delay(1000);
}
