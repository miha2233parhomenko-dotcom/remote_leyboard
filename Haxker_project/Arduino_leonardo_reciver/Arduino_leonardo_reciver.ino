#include <SoftwareSerial.h>
#include <Keyboard.h>

// === НАСТРОЙКА ПИНОВ ===
const int BT_RX = 10;  // К TX модуля
const int BT_TX = 11;  // К RX модуля
const int LED_PIN = 13;

SoftwareSerial BTSerial(BT_RX, BT_TX);

void setup() {
  Serial.begin(9600);      // Для отладки
  BTSerial.begin(38400);   // Для Bluetooth
  
  Keyboard.begin();
  
  pinMode(LED_PIN, OUTPUT);
  
  Serial.println("========================================");
  Serial.println("  ARDUINO LEONARDO RECEIVER");
  Serial.println("========================================");
  Serial.println("Жду команды по Bluetooth...");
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
  if (BTSerial.available()) {
    String command = BTSerial.readStringUntil('\n');
    command.trim();
    
    if (command.length() > 0) {
      Serial.print("[BT] Получено: ");
      Serial.println(command);
      
      digitalWrite(LED_PIN, HIGH);
      processCommand(command);
      delay(100);
      digitalWrite(LED_PIN, LOW);
    }
  }
}

void processCommand(String cmd) {
  // ========================================
  // 1. ОБЫЧНЫЕ СИМВОЛЫ (буквы, цифры, знаки)
  // ========================================
  if (cmd.length() == 1) {
    char ch = cmd.charAt(0);
    Keyboard.print(ch);
    Serial.print("▶ Напечатано: ");
    Serial.println(ch);
    return;
  }
  
  // ========================================
  // 2. СПЕЦИАЛЬНЫЕ КЛАВИШИ [ключ]
  // ========================================
  if (cmd.startsWith("[") && cmd.endsWith("]")) {
    String key = cmd.substring(1, cmd.length() - 1);
    key.toLowerCase();
    
    // --- Навигация ---
    if (key == "up") { Keyboard.press(KEY_UP_ARROW); }
    else if (key == "down") { Keyboard.press(KEY_DOWN_ARROW); }
    else if (key == "left") { Keyboard.press(KEY_LEFT_ARROW); }
    else if (key == "right") { Keyboard.press(KEY_RIGHT_ARROW); }
    else if (key == "home") { Keyboard.press(KEY_HOME); }
    else if (key == "end") { Keyboard.press(KEY_END); }
    else if (key == "pageup" || key == "pgup") { Keyboard.press(KEY_PAGE_UP); }
    else if (key == "pagedown" || key == "pgdn") { Keyboard.press(KEY_PAGE_DOWN); }
    
    // --- Управление ---
    else if (key == "enter" || key == "return") { Keyboard.press(KEY_RETURN); }
    else if (key == "space") { Keyboard.print(" "); }
    else if (key == "esc") { Keyboard.press(KEY_ESC); }
    else if (key == "tab") { Keyboard.press(KEY_TAB); }
    else if (key == "backspace") { Keyboard.press(KEY_BACKSPACE); }
    else if (key == "delete" || key == "del") { Keyboard.press(KEY_DELETE); }
    else if (key == "insert" || key == "ins") { Keyboard.press(KEY_INSERT); }
    
    // --- Функциональные клавиши ---
    else if (key == "f1") { Keyboard.press(KEY_F1); }
    else if (key == "f2") { Keyboard.press(KEY_F2); }
    else if (key == "f3") { Keyboard.press(KEY_F3); }
    else if (key == "f4") { Keyboard.press(KEY_F4); }
    else if (key == "f5") { Keyboard.press(KEY_F5); }
    else if (key == "f6") { Keyboard.press(KEY_F6); }
    else if (key == "f7") { Keyboard.press(KEY_F7); }
    else if (key == "f8") { Keyboard.press(KEY_F8); }
    else if (key == "f9") { Keyboard.press(KEY_F9); }
    else if (key == "f10") { Keyboard.press(KEY_F10); }
    else if (key == "f11") { Keyboard.press(KEY_F11); }
    else if (key == "f12") { Keyboard.press(KEY_F12); }
    
    // --- Модификаторы (одиночные) ---
    else if (key == "ctrl") { Keyboard.press(KEY_LEFT_CTRL); }
    else if (key == "shift") { Keyboard.press(KEY_LEFT_SHIFT); }
    else if (key == "alt") { Keyboard.press(KEY_LEFT_ALT); }
    else if (key == "win" || key == "gui") { Keyboard.press(KEY_LEFT_GUI); }
    
    // --- Если клавиша не распознана ---
    else {
      Serial.print("⚠ Неизвестная клавиша: ");
      Serial.println(key);
      return;
    }
    
    delay(50);
    Keyboard.releaseAll();
    Serial.print("▶ Нажата: ");
    Serial.println(key);
    return;
  }
  
  // ========================================
  // 3. КОМБИНАЦИИ КЛАВИШ
  // ========================================
  
  // --- Ctrl+... ---
  if (cmd.startsWith("ctrl+")) {
    String combo = cmd.substring(5);
    combo.toLowerCase();
    
    Keyboard.press(KEY_LEFT_CTRL);
    
    if (combo.length() == 1) {
      Keyboard.print(combo);
    } else if (combo == "shift+esc") {
      Keyboard.press(KEY_LEFT_SHIFT);
      Keyboard.press(KEY_ESC);
    } else if (combo == "alt+del") {
      Keyboard.press(KEY_LEFT_ALT);
      Keyboard.press(KEY_DELETE);
    } else if (combo == "c") {
      Keyboard.print("c");
    } else if (combo == "v") {
      Keyboard.print("v");
    } else if (combo == "x") {
      Keyboard.print("x");
    } else if (combo == "z") {
      Keyboard.print("z");
    } else if (combo == "a") {
      Keyboard.print("a");
    } else if (combo == "s") {
      Keyboard.print("s");
    } else if (combo == "o") {
      Keyboard.print("o");
    } else if (combo == "n") {
      Keyboard.print("n");
    } else if (combo == "p") {
      Keyboard.print("p");
    } else if (combo == "f") {
      Keyboard.print("f");
    } else if (combo == "t") {
      Keyboard.print("t");
    } else if (combo == "w") {
      Keyboard.print("w");
    } else if (combo == "q") {
      Keyboard.print("q");
    }
    
    delay(50);
    Keyboard.releaseAll();
    Serial.print("▶ Ctrl+");
    Serial.println(combo);
    return;
  }
  
  // --- Alt+... ---
  if (cmd.startsWith("alt+")) {
    String combo = cmd.substring(4);
    combo.toLowerCase();
    
    Keyboard.press(KEY_LEFT_ALT);
    
    if (combo == "tab") {
      Keyboard.press(KEY_TAB);
    } else if (combo == "f4") {
      Keyboard.press(KEY_F4);
    } else if (combo.length() == 1) {
      Keyboard.print(combo);
    }
    
    delay(50);
    Keyboard.releaseAll();
    Serial.print("▶ Alt+");
    Serial.println(combo);
    return;
  }
  
  // --- Shift+... ---
  if (cmd.startsWith("shift+")) {
    String combo = cmd.substring(6);
    combo.toUpperCase();
    
    Keyboard.press(KEY_LEFT_SHIFT);
    
    if (combo.length() == 1) {
      Keyboard.print(combo);
    }
    
    delay(50);
    Keyboard.releaseAll();
    Serial.print("▶ Shift+");
    Serial.println(combo);
    return;
  }
  
  // --- Win+... ---
  if (cmd.startsWith("win+") || cmd.startsWith("gui+")) {
    String combo = cmd.substring(4);
    combo.toLowerCase();
    
    Keyboard.press(KEY_LEFT_GUI);
    
    if (combo.length() == 1) {
      Keyboard.print(combo);
    } else if (combo == "d") {
      Keyboard.print("d");
    } else if (combo == "e") {
      Keyboard.print("e");
    } else if (combo == "r") {
      Keyboard.print("r");
    } else if (combo == "l") {
      Keyboard.print("l");
    } else if (combo == "i") {
      Keyboard.print("i");
    } else if (combo == "s") {
      Keyboard.print("s");
    }
    
    delay(50);
    Keyboard.releaseAll();
    Serial.print("▶ Win+");
    Serial.println(combo);
    return;
  }
  
  // ========================================
  // 4. ГОТОВЫЕ КОМАНДЫ
  // ========================================
  if (cmd == "copy") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("c");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Копировать");
    return;
  }
  
  if (cmd == "paste") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("v");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Вставить");
    return;
  }
  
  if (cmd == "cut") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("x");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Вырезать");
    return;
  }
  
  if (cmd == "undo") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("z");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Отменить");
    return;
  }
  
  if (cmd == "select_all") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("a");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Выделить всё");
    return;
  }
  
  if (cmd == "save") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("s");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Сохранить");
    return;
  }
  
  if (cmd == "open") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("o");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Открыть");
    return;
  }
  
  if (cmd == "new") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("n");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Новый");
    return;
  }
  
  if (cmd == "print") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("p");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Печать");
    return;
  }
  
  if (cmd == "find") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.print("f");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Поиск");
    return;
  }
  
  if (cmd == "task_manager") {
    Keyboard.press(KEY_LEFT_CTRL);
    Keyboard.press(KEY_LEFT_SHIFT);
    Keyboard.press(KEY_ESC);
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Диспетчер задач");
    return;
  }
  
  if (cmd == "show_desktop") {
    Keyboard.press(KEY_LEFT_GUI);
    Keyboard.print("d");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Показать рабочий стол");
    return;
  }
  
  if (cmd == "lock") {
    Keyboard.press(KEY_LEFT_GUI);
    Keyboard.print("l");
    delay(50);
    Keyboard.releaseAll();
    Serial.println("▶ Блокировка");
    return;
  }
  
  Serial.print("⚠ Неизвестная команда: ");
  Serial.println(cmd);
}