import math
import tkinter as tk
from tkinter import ttk, messagebox


class Link:
    """Модель одного звена манипулятора."""

    def __init__(self, length, angle=0.0):
        self.length = length
        self.angle = angle


class Manipulator:
    """Базовая модель двухзвенного манипулятора на плоскости."""

    def __init__(self, link1, link2):
        self.link1 = link1
        self.link2 = link2

    def forward_kinematics(self):
        """Расчёт прямой задачи кинематики (координаты сустава и схвата)."""
        r1 = math.radians(self.link1.angle)
        r2 = math.radians(self.link1.angle + self.link2.angle)
        x1 = self.link1.length * math.cos(r1)
        y1 = self.link1.length * math.sin(r1)
        x2 = x1 + self.link2.length * math.cos(r2)
        y2 = y1 + self.link2.length * math.sin(r2)
        return x1, y1, x2, y2

    def __str__(self):
        """Строковое представление текущего положения схвата."""
        _, _, x2, y2 = self.forward_kinematics()
        return f"Манипулятор: Схват расположен в X={x2:.2f} м, Y={y2:.2f} м"


class PlanarArm(Manipulator):
    """Плоский манипулятор с конструктивными ограничениями углов суставов."""

    LIMIT_1 = (-90.0, 90.0)
    LIMIT_2 = (-120.0, 120.0)

    def __init__(self, link1, link2):
        super().__init__(link1, link2)

    @property
    def angle1(self):
        return self.link1.angle

    @angle1.setter
    def angle1(self, val):
        low, high = self.LIMIT_1
        if not (low <= val <= high):
            raise ValueError(f"Угол звена 1 должен быть в пределах {low}°...{high}°")
        self.link1.angle = val

    @property
    def angle2(self):
        return self.link2.angle

    @angle2.setter
    def angle2(self, val):
        low, high = self.LIMIT_2
        if not (low <= val <= high):
            raise ValueError(f"Угол звена 2 должен быть в пределах {low}°...{high}°")
        self.link2.angle = val


class ManipulatorApp(tk.Tk):
    """Главное окно графического интерфейса управления манипулятором."""

    SCALE = 80   # масштабирование: пикселей на 1 метр
    SIZE = 400   # размер стороны квадратного холста, пикс.

    def __init__(self, arm):
        super().__init__()
        self.arm = arm
        self.title("Управление двухзвенным манипулятором")
        self.resizable(False, False)

        # Связанные переменные интерфейса
        self.a1_var = tk.DoubleVar(value=arm.angle1)
        self.a2_var = tk.DoubleVar(value=arm.angle2)
        self.info = tk.StringVar()

        self._build_widgets()
        self._redraw()

    def _build_widgets(self):
        """Создание и размещение виджетов на главном окне."""
        self.canvas = tk.Canvas(self, width=self.SIZE, height=self.SIZE, bg="white")
        self.canvas.grid(row=0, column=0, padx=10, pady=10)

        panel = ttk.LabelFrame(self, text="Панель суставов")
        panel.grid(row=0, column=1, sticky="n", padx=10, pady=10)

        # Ползунки заданы чуть шире рабочих пределов для демонстрации блокировки
        controls = [
            ("Угол Звена 1 (от -90 до 90):", self.a1_var, self._on_a1, "-90°      0°      90°"),
            ("Угол Звена 2 (от -120 до 120):", self.a2_var, self._on_a2, "-120°     0°     120°"),
        ]
        for text, var, cmd, ticks in controls:
            ttk.Label(panel, text=text).pack(anchor="w", padx=5, pady=(5, 0))
            ttk.Scale(panel, from_=-150, to=150, variable=var, command=cmd).pack(fill="x", padx=5)
            ttk.Label(panel, text=ticks, font=("Consolas", 8), foreground="#777").pack(pady=(0, 5))

        ttk.Button(panel, text="Сбросить углы", command=self._reset).pack(fill="x", padx=5, pady=10)
        ttk.Label(self, textvariable=self.info, font=("Arial", 10, "bold")).grid(
            row=1, column=0, columnspan=2, pady=5
        )

    # ----- Обработчики событий -----

    def _on_a1(self, val):
        try:
            self.arm.angle1 = float(val)
        except ValueError as err:
            self.a1_var.set(self.arm.angle1)  # блокировка ползунка на допустимом значении
            messagebox.showwarning("Ограничение сустава", str(err))
        self._redraw()

    def _on_a2(self, val):
        try:
            self.arm.angle2 = float(val)
        except ValueError as err:
            self.a2_var.set(self.arm.angle2)  # блокировка ползунка на допустимом значении
            messagebox.showwarning("Ограничение сустава", str(err))
        self._redraw()

    def _reset(self):
        """Сброс углов звеньев в нулевое положение."""
        self.arm.angle1 = 0.0
        self.arm.angle2 = 0.0
        self.a1_var.set(0.0)
        self.a2_var.set(0.0)
        self._redraw()

    # ----- Отрисовка -----

    def _px(self, x, y):
        """Перевод декартовых координат (м) в экранные координаты холста (пикс.)."""
        c = self.SIZE / 2
        return c + x * self.SCALE, c - y * self.SCALE

    def _redraw(self):
        """Перерисовка осей, звеньев манипулятора и строки состояния."""
        self.canvas.delete("all")
        x1, y1, x2, y2 = self.arm.forward_kinematics()
        p0, p1, p2 = self._px(0, 0), self._px(x1, y1), self._px(x2, y2)

        # Координатные оси
        self.canvas.create_line(0, self.SIZE / 2, self.SIZE, self.SIZE / 2, fill="#eee")
        self.canvas.create_line(self.SIZE / 2, 0, self.SIZE / 2, self.SIZE, fill="#eee")

        # Звенья манипулятора
        self.canvas.create_line(*p0, *p1, width=6, fill="blue", capstyle="round")
        self.canvas.create_line(*p1, *p2, width=4, fill="green", capstyle="round")

        # Шарниры и точка схвата
        for p, color, r in [(p0, "red", 6), (p1, "black", 5), (p2, "magenta", 4)]:
            self.canvas.create_oval(p[0] - r, p[1] - r, p[0] + r, p[1] + r, fill=color)

        self.info.set(f"{self.arm} | Углы: {self.arm.angle1:.1f}°, {self.arm.angle2:.1f}°")


def main():
    """Точка входа в приложение."""
    arm = PlanarArm(Link(1.3), Link(1.0))
    app = ManipulatorApp(arm)
    app.mainloop()


if __name__ == "__main__":
    main()
