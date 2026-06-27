import serial
import keyboard
import time
import sys
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import tkinter.font as tkfont

# === НАСТРОЙКИ ===
PORT = 'COM6'
BAUDRATE = 9600


class WirelessKeyboardGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("⛏️ Беспроводная Клавиатура")
        self.root.geometry("1050x900")
        self.root.resizable(False, False)
        self.root.configure(bg='#1e1e1e')

        # Загрузка шрифтов
        self.load_fonts()

        # Переменные
        self.ser = None
        self.listening = True
        self.key_buttons = {}
        self.key_states = {}

        # Создание интерфейса
        self.create_widgets()

        # Подключение к Arduino
        self.connect_arduino()

        # Запуск слушателя клавиатуры
        self.start_keyboard_listener()

        # Обработка закрытия
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def load_fonts(self):
        """Загрузка шрифтов"""
        self.minecraft_fonts = [
            'Minecraft Rus Regular',
            'Minecraft Rus',
            'Minecraft Regular',
            'Minecraft',
            'Minecraft Ten',
            'Minecraftia',
            'Courier New',
            'Consolas',
        ]

        self.available_fonts = []
        for font_name in self.minecraft_fonts:
            try:
                test_font = tkfont.Font(family=font_name, size=10)
                actual_family = test_font.actual('family')
                if actual_family == font_name or actual_family.lower() == font_name.lower():
                    self.available_fonts.append(font_name)
                    print(f"✅ Найден шрифт: {font_name}")
                else:
                    print(f"⚠️ Шрифт не найден: {font_name} (фактический: {actual_family})")
            except Exception as e:
                print(f"❌ Ошибка при проверке шрифта {font_name}: {e}")
                continue

        if not self.available_fonts:
            self.available_fonts = ['Courier New', 'Consolas', 'TkFixedFont']
            print("⚠️ Шрифт Minecraft не найден, используются стандартные")

        self.minecraft_font = self.available_fonts[0]
        self.is_minecraft = 'Minecraft' in self.minecraft_font or 'Minecraftia' in self.minecraft_font

        if self.is_minecraft:
            print(f"✅ ИСПОЛЬЗУЕТСЯ ШРИФТ: {self.minecraft_font}")
        else:
            print(f"⚠️ ИСПОЛЬЗУЕТСЯ ШРИФТ: {self.minecraft_font}")

    def get_font(self, size, bold=False, italic=False):
        """Получение шрифта с нужными параметрами"""
        weight = 'bold' if bold else 'normal'
        slant = 'italic' if italic else 'roman'
        return (self.minecraft_font, size, weight, slant)

    def create_widgets(self):
        """Создание всех виджетов"""
        # Главный контейнер
        main_frame = tk.Frame(self.root, bg='#1e1e1e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Верхняя панель
        top_frame = tk.Frame(main_frame, bg='#1e1e1e')
        top_frame.pack(fill=tk.X, pady=(0, 10))

        # Заголовок и статус
        title = tk.Label(
            top_frame,
            text="⛏️ БЕСПРОВОДНАЯ КЛАВИАТУРА",
            font=self.get_font(16, bold=True),
            fg='#7fff00',
            bg='#1e1e1e'
        )
        title.pack(side=tk.LEFT)

        self.status_label = tk.Label(
            top_frame,
            text="🔴 Нет подключения",
            font=self.get_font(10, bold=True),
            fg='#ff4444',
            bg='#1e1e1e'
        )
        self.status_label.pack(side=tk.RIGHT)

        # Разделитель
        separator = tk.Frame(main_frame, height=2, bg='#3d3d3d')
        separator.pack(fill=tk.X, pady=(0, 10))

        # === КЛАВИАТУРА ===
        keyboard_frame = tk.Frame(main_frame, bg='#1e1e1e')
        keyboard_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.create_keyboard(keyboard_frame)

        # === НИЖНЯЯ ПАНЕЛЬ ===
        bottom_frame = tk.Frame(main_frame, bg='#1e1e1e')
        bottom_frame.pack(fill=tk.X, pady=(5, 0))

        # Поле ввода текста
        input_frame = tk.Frame(bottom_frame, bg='#1e1e1e')
        input_frame.pack(fill=tk.X, pady=(0, 5))

        input_label = tk.Label(
            input_frame,
            text="📝 Текст:",
            font=self.get_font(10),
            fg='#ffffff',
            bg='#1e1e1e'
        )
        input_label.pack(side=tk.LEFT, padx=(0, 5))

        self.input_field = tk.Entry(
            input_frame,
            font=self.get_font(11),
            bg='#2d2d2d',
            fg='#7fff00',
            insertbackground='#7fff00',
            relief=tk.FLAT,
            highlightthickness=1,
            highlightcolor='#7fff00',
            highlightbackground='#3d3d3d'
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        self.input_field.bind('<Return>', lambda e: self.send_text())

        send_btn = tk.Button(
            input_frame,
            text="Отправить",
            font=self.get_font(9, bold=True),
            bg='#3d3d3d',
            fg='#7fff00',
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.send_text
        )
        send_btn.pack(side=tk.RIGHT)

        # Кнопки управления
        control_frame = tk.Frame(bottom_frame, bg='#1e1e1e')
        control_frame.pack(fill=tk.X, pady=(5, 0))

        clear_btn = tk.Button(
            control_frame,
            text="🗑️ Очистить лог",
            font=self.get_font(9, bold=True),
            bg='#3d3d3d',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.clear_log
        )
        clear_btn.pack(side=tk.LEFT, padx=(0, 5))

        reconnect_btn = tk.Button(
            control_frame,
            text="🔄 Переподключить",
            font=self.get_font(9, bold=True),
            bg='#3d3d3d',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor='hand2',
            command=self.reconnect
        )
        reconnect_btn.pack(side=tk.LEFT)

        # Лог
        log_label = tk.Label(
            bottom_frame,
            text="📋 Лог:",
            font=self.get_font(10),
            fg='#ffffff',
            bg='#1e1e1e'
        )
        log_label.pack(anchor='w', pady=(10, 2))

        self.log_area = scrolledtext.ScrolledText(
            bottom_frame,
            font=self.get_font(9),
            bg='#2d2d2d',
            fg='#7fff00',
            insertbackground='#7fff00',
            height=5,
            relief=tk.FLAT,
            highlightthickness=1,
            highlightcolor='#7fff00',
            highlightbackground='#3d3d3d'
        )
        self.log_area.pack(fill=tk.X, pady=(0, 5))

        info_label = tk.Label(
            bottom_frame,
            text="ESC - выход | Нажимайте клавиши на физической клавиатуре для подсветки",
            font=self.get_font(8),
            fg='#666666',
            bg='#1e1e1e'
        )
        info_label.pack()

        self.log(f"🟢 Приложение запущено")

    def create_keyboard(self, parent):
        """Создание виртуальной клавиатуры"""
        # Цвета
        self.key_bg_normal = '#2d2d2d'
        self.key_bg_hover = '#3d3d3d'
        self.key_bg_pressed = '#7fff00'
        self.key_fg_normal = '#cccccc'
        self.key_fg_pressed = '#1e1e1e'

        # === РЯД F1-F12 ===
        f_row = tk.Frame(parent, bg='#1e1e1e')
        f_row.pack(pady=2)

        # Добавляем ESC перед F1
        esc_btn = tk.Button(
            f_row,
            text="ESC",
            font=self.get_font(9, bold=True),
            bg=self.key_bg_normal,
            fg=self.key_fg_normal,
            relief=tk.FLAT,
            width=4,
            height=1,
            cursor='hand2',
            command=lambda: self.on_keyboard_click('ESC')
        )

        def on_enter_esc(e, b=esc_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_hover

        def on_leave_esc(e, b=esc_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_normal

        esc_btn.bind('<Enter>', on_enter_esc)
        esc_btn.bind('<Leave>', on_leave_esc)
        esc_btn.pack(side=tk.LEFT, padx=1, pady=1)

        self.key_buttons['esc'] = esc_btn
        self.key_states['esc'] = False

        # Разделитель после ESC
        sep_esc = tk.Frame(f_row, width=10, bg='#1e1e1e')
        sep_esc.pack(side=tk.LEFT)

        f_keys = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12']
        for key in f_keys:
            btn = tk.Button(
                f_row,
                text=key,
                font=self.get_font(9, bold=True),
                bg=self.key_bg_normal,
                fg=self.key_fg_normal,
                relief=tk.FLAT,
                width=4,
                height=1,
                cursor='hand2',
                command=lambda k=key: self.on_keyboard_click(k)
            )

            def on_enter(e, b=btn):
                if b['bg'] != self.key_bg_pressed:
                    b['bg'] = self.key_bg_hover

            def on_leave(e, b=btn):
                if b['bg'] != self.key_bg_pressed:
                    b['bg'] = self.key_bg_normal

            btn.bind('<Enter>', on_enter)
            btn.bind('<Leave>', on_leave)
            btn.pack(side=tk.LEFT, padx=1, pady=1)

            self.key_buttons[key.lower()] = btn
            self.key_states[key.lower()] = False

        # Разделитель
        sep = tk.Frame(parent, height=2, bg='#3d3d3d')
        sep.pack(fill=tk.X, pady=5)

        # Основная клавиатура
        rows = [
            # Ряд 1 (цифры)
            ['`', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '-', '=', '⌫'],
            # Ряд 2
            ['Tab', 'Q', 'W', 'E', 'R', 'T', 'Y', 'U', 'I', 'O', 'P', '[', ']', '\\'],
            # Ряд 3
            ['Caps', 'A', 'S', 'D', 'F', 'G', 'H', 'J', 'K', 'L', ';', "'", 'Enter'],
            # Ряд 4
            ['Shift', 'Z', 'X', 'C', 'V', 'B', 'N', 'M', ',', '.', '/', 'Shift'],
            # Ряд 5 (нижний)
            ['Ctrl', 'Win', 'Alt', 'Space', 'Alt', 'Win', 'Ctrl']
        ]

        # Ширина кнопок
        key_widths = {
            '⌫': 2, 'Tab': 1.5, 'Caps': 1.5, 'Enter': 2,
            'Shift': 2, 'Space': 6, 'Ctrl': 1.5, 'Win': 1.5, 'Alt': 1.5,
            '`': 1, '\\': 1
        }

        for row_idx, row in enumerate(rows):
            row_frame = tk.Frame(parent, bg='#1e1e1e')
            row_frame.pack(pady=2)

            for key in row:
                # Определяем ширину
                width = key_widths.get(key, 1)
                if key in ['⌫', 'Enter', 'Shift']:
                    width = key_widths.get(key, 2)
                elif key == 'Space':
                    width = 6

                # Создаем кнопку
                btn = tk.Button(
                    row_frame,
                    text=key,
                    font=self.get_font(10, bold=True),
                    bg=self.key_bg_normal,
                    fg=self.key_fg_normal,
                    relief=tk.FLAT,
                    width=int(width * 4),
                    height=1,
                    cursor='hand2',
                    command=lambda k=key: self.on_keyboard_click(k)
                )

                # Эффект наведения
                def on_enter(e, b=btn):
                    if b['bg'] != self.key_bg_pressed:
                        b['bg'] = self.key_bg_hover

                def on_leave(e, b=btn):
                    if b['bg'] != self.key_bg_pressed:
                        b['bg'] = self.key_bg_normal

                btn.bind('<Enter>', on_enter)
                btn.bind('<Leave>', on_leave)

                btn.pack(side=tk.LEFT, padx=1, pady=1)

                # Сохраняем ссылку на кнопку
                self.key_buttons[key.lower()] = btn
                self.key_states[key.lower()] = False

                # Дополнительные названия
                if key == '⌫':
                    self.key_buttons['backspace'] = btn
                elif key == 'Caps':
                    self.key_buttons['caps lock'] = btn
                elif key == 'Enter':
                    self.key_buttons['enter'] = btn
                elif key == 'Shift':
                    self.key_buttons['shift'] = btn
                elif key == 'Ctrl':
                    self.key_buttons['ctrl'] = btn
                elif key == 'Win':
                    self.key_buttons['windows'] = btn
                    self.key_buttons['cmd'] = btn
                elif key == 'Alt':
                    self.key_buttons['alt'] = btn
                elif key == 'Space':
                    self.key_buttons['space'] = btn

        # === СТРЕЛКИ ===
        # Добавляем блок со стрелками справа от основной клавиатуры
        arrows_frame = tk.Frame(parent, bg='#1e1e1e')
        arrows_frame.pack(pady=2)

        # Пустой отступ слева для выравнивания
        spacer = tk.Frame(arrows_frame, width=200, bg='#1e1e1e')
        spacer.pack(side=tk.LEFT)

        # Контейнер для стрелок
        arrows_container = tk.Frame(arrows_frame, bg='#1e1e1e')
        arrows_container.pack(side=tk.RIGHT)

        # Стрелка вверх
        up_btn = tk.Button(
            arrows_container,
            text="↑",
            font=self.get_font(12, bold=True),
            bg=self.key_bg_normal,
            fg=self.key_fg_normal,
            relief=tk.FLAT,
            width=4,
            height=1,
            cursor='hand2',
            command=lambda: self.on_keyboard_click('Up')
        )

        def on_enter_up(e, b=up_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_hover

        def on_leave_up(e, b=up_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_normal

        up_btn.bind('<Enter>', on_enter_up)
        up_btn.bind('<Leave>', on_leave_up)
        up_btn.grid(row=0, column=1, padx=1, pady=1)
        self.key_buttons['up'] = up_btn
        self.key_states['up'] = False

        # Стрелка влево
        left_btn = tk.Button(
            arrows_container,
            text="←",
            font=self.get_font(12, bold=True),
            bg=self.key_bg_normal,
            fg=self.key_fg_normal,
            relief=tk.FLAT,
            width=4,
            height=1,
            cursor='hand2',
            command=lambda: self.on_keyboard_click('Left')
        )

        def on_enter_left(e, b=left_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_hover

        def on_leave_left(e, b=left_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_normal

        left_btn.bind('<Enter>', on_enter_left)
        left_btn.bind('<Leave>', on_leave_left)
        left_btn.grid(row=1, column=0, padx=1, pady=1)
        self.key_buttons['left'] = left_btn
        self.key_states['left'] = False

        # Стрелка вниз
        down_btn = tk.Button(
            arrows_container,
            text="↓",
            font=self.get_font(12, bold=True),
            bg=self.key_bg_normal,
            fg=self.key_fg_normal,
            relief=tk.FLAT,
            width=4,
            height=1,
            cursor='hand2',
            command=lambda: self.on_keyboard_click('Down')
        )

        def on_enter_down(e, b=down_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_hover

        def on_leave_down(e, b=down_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_normal

        down_btn.bind('<Enter>', on_enter_down)
        down_btn.bind('<Leave>', on_leave_down)
        down_btn.grid(row=1, column=1, padx=1, pady=1)
        self.key_buttons['down'] = down_btn
        self.key_states['down'] = False

        # Стрелка вправо
        right_btn = tk.Button(
            arrows_container,
            text="→",
            font=self.get_font(12, bold=True),
            bg=self.key_bg_normal,
            fg=self.key_fg_normal,
            relief=tk.FLAT,
            width=4,
            height=1,
            cursor='hand2',
            command=lambda: self.on_keyboard_click('Right')
        )

        def on_enter_right(e, b=right_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_hover

        def on_leave_right(e, b=right_btn):
            if b['bg'] != self.key_bg_pressed:
                b['bg'] = self.key_bg_normal

        right_btn.bind('<Enter>', on_enter_right)
        right_btn.bind('<Leave>', on_leave_right)
        right_btn.grid(row=1, column=2, padx=1, pady=1)
        self.key_buttons['right'] = right_btn
        self.key_states['right'] = False

    def highlight_key(self, key_name, pressed=True):
        """Подсветка кнопки на виртуальной клавиатуре"""
        key_lower = key_name.lower()

        # Поиск кнопки
        btn = None
        for k, b in self.key_buttons.items():
            if k == key_lower:
                btn = b
                break

        if btn:
            if pressed:
                btn['bg'] = self.key_bg_pressed
                btn['fg'] = self.key_fg_pressed
                self.key_states[key_lower] = True

                # Сброс через 200мс
                def reset():
                    if self.key_states.get(key_lower, False):
                        btn['bg'] = self.key_bg_normal
                        btn['fg'] = self.key_fg_normal
                        self.key_states[key_lower] = False

                self.root.after(200, reset)
            else:
                btn['bg'] = self.key_bg_normal
                btn['fg'] = self.key_fg_normal
                self.key_states[key_lower] = False

    def on_keyboard_click(self, key):
        """Обработка клика по кнопке клавиатуры"""
        # Подсветка
        self.highlight_key(key, True)

        # Отправка команды
        if key == '⌫':
            self.send_command('backspace')
        elif key == 'Caps':
            self.send_command('caps_lock')
        elif key == 'Enter':
            self.send_command('enter')
        elif key == 'Shift':
            self.send_command('shift')
        elif key == 'Ctrl':
            self.send_command('ctrl')
        elif key == 'Win':
            self.send_command('windows')
        elif key == 'Alt':
            self.send_command('alt')
        elif key == 'Space':
            self.send_command('space')
        elif key == 'ESC':
            self.send_command('esc')
        elif key == 'Up':
            self.send_command('up')
        elif key == 'Down':
            self.send_command('down')
        elif key == 'Left':
            self.send_command('left')
        elif key == 'Right':
            self.send_command('right')
        else:
            self.send_command(key.lower())

    def connect_arduino(self):
        """Подключение к Arduino"""
        try:
            if self.ser and self.ser.is_open:
                self.ser.close()
                time.sleep(0.5)

            self.ser = serial.Serial(PORT, BAUDRATE, timeout=1)
            time.sleep(2)
            self.status_label.config(
                text=f"🟢 Подключено к {PORT}",
                fg='#7fff00'
            )
            self.log(f"✅ Подключено к {PORT}")
            return True
        except Exception as e:
            self.status_label.config(
                text=f"🔴 Ошибка: {e}",
                fg='#ff4444'
            )
            self.log(f"❌ Ошибка подключения: {e}")
            return False

    def send_command(self, key):
        """Отправка команды на Arduino"""
        if not self.ser or not self.ser.is_open:
            self.log("⚠️ Arduino не подключена!")
            return False

        try:
            self.ser.write((key + '\n').encode())
            self.log(f"📤 {key}")
            return True
        except Exception as e:
            self.log(f"❌ Ошибка отправки: {e}")
            return False

    def send_text(self):
        """Отправка текста по символам"""
        text = self.input_field.get()
        if not text:
            return

        self.log(f"📝 Отправка текста: {text}")
        success = True

        for char in text:
            if char == ' ':
                cmd = 'space'
            else:
                cmd = char
                # Подсветка кнопки
                self.highlight_key(char, True)
            if not self.send_command(cmd):
                success = False
                break
            time.sleep(0.03)
            self.root.update()

        if success:
            self.log("✅ Текст отправлен успешно")
        else:
            self.log("❌ Ошибка при отправке текста")

        self.input_field.delete(0, tk.END)

    def start_keyboard_listener(self):
        """Запуск слушателя клавиатуры"""
        self.listening = True
        self.keyboard_thread = threading.Thread(target=self.keyboard_listener, daemon=True)
        self.keyboard_thread.start()

    def keyboard_listener(self):
        """Слушатель клавиатуры"""

        def on_press(event):
            if not self.listening:
                return

            # Подсветка кнопки
            if event.name in ['ctrl', 'shift', 'alt', 'windows', 'cmd']:
                self.root.after(0, lambda: self.highlight_key(event.name, True))
                return

            # Подсветка основной клавиши
            self.root.after(0, lambda: self.highlight_key(event.name, True))

            # Проверяем комбинации
            mods = []
            if keyboard.is_pressed('ctrl'): mods.append('ctrl')
            if keyboard.is_pressed('shift'): mods.append('shift')
            if keyboard.is_pressed('alt'): mods.append('alt')
            if keyboard.is_pressed('windows') or keyboard.is_pressed('cmd'):
                mods.append('win')

            if mods:
                mods.sort()
                combo = '+'.join(mods) + '+' + event.name
                self.send_command(combo)
            else:
                if len(event.name) == 1:
                    self.send_command(event.name)
                else:
                    self.send_command(f'[{event.name}]')

        def on_release(event):
            if event.name == 'esc':
                self.root.after(0, self.on_close)
            # Сброс подсветки
            self.root.after(0, lambda: self.highlight_key(event.name, False))

        keyboard.on_press(on_press)
        keyboard.on_release(on_release)
        keyboard.wait()

    def log(self, message):
        """Добавление записи в лог"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_area.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_area.see(tk.END)
        self.root.update()

    def clear_log(self):
        """Очистка лога"""
        self.log_area.delete(1.0, tk.END)
        self.log("🗑️ Лог очищен")

    def reconnect(self):
        """Переподключение"""
        self.log("🔄 Переподключение...")
        self.connect_arduino()

    def on_close(self):
        """Закрытие приложения"""
        self.listening = False
        if self.ser and self.ser.is_open:
            self.ser.close()
        self.root.quit()
        self.root.destroy()
        sys.exit(0)


def main():
    root = tk.Tk()
    app = WirelessKeyboardGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()