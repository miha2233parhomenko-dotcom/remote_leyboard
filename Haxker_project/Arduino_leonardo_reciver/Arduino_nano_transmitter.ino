#include <SoftwareSerial.h>

// === НАСТРОЙКА ПИНОВ ===
const int BT_RX = 10;  // К TX модуля
const int BT_TX = 11;  // К RX модуля
const int LED_PIN = 13;

SoftwareSerial BTSerial(BT_RX, BT_TX);

void setup() {
  Serial.begin(9600);      // Для связи с компьютером (Python)
  BTSerial.begin(38400);   // Для связи с Arduino Leonardo по Bluetooth
  
  pinMode(LED_PIN, OUTPUT);
  
  Serial.println("========================================");
  Serial.println("  ARDUINO TRANSMITTER (MASTER)");
  Serial.println("========================================");
  Serial.println("Жду команды от компьютера...");
  Serial.println("Отправляю по Bluetooth на Arduino Leonardo");
  Serial.println("========================================");
  Serial.println();
  
  // Индикация запуска
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(200);
    digitalWrite(LED_PIN, LOW);
    delay(200);
  }
}

void loop() {
  // === ПРИЕМ ОТ КОМПЬЮТЕРА (через USB) ===
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();
    
    if (command.length() > 0) {
      Serial.print("[USB] Получено от компьютера: ");
      Serial.println(command);
      
      // Мигаем светодиодом
      digitalWrite(LED_PIN, HIGH);
      
      // Отправляем по Bluetooth на Arduino Leonardo
      BTSerial.println(command);
      Serial.print("[BT] Отправлено на Leonardo: ");
      Serial.println(command);
      
      delay(100);
      digitalWrite(LED_PIN, LOW);
    }
  }
  
  // === ПРИЕМ ОТВЕТА ОТ ARDUINO LEONARDO (опционально) ===
  if (BTSerial.available()) {
    String response = BTSerial.readString();
    Serial.print("[BT] Ответ от Leonardo: ");
    Serial.println(response);
  }
}