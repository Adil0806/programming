import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp
from scipy.optimize import root

# =====================================================================
# 1. МОДЕЛИРОВАНИЕ ДИНАМИКИ МАЯТНИКОВОГО ЗВЕНА (РЕШЕНИЕ ОДУ)
# =====================================================================

# Физические константы системы (Вариант 1)
J = 0.2       # Момент инерции звена, кг*м^2
m = 1.5       # Масса звена, кг
L = 0.4       # Расстояние до центра масс, м
g = 9.81      # Ускорение свободного падения, м/с^2
b = 0.15      # Коэффициент вязкого трения, Н*м*с/рад
Mc = 0.08     # Момент сухого трения, Н*м

def pendulum_dynamics(t, state):
    """
    Правая часть системы ОДУ 1-го порядка при свободном выбеге:
    state[0] = theta (угол, рад)
    state[1] = omega (угловая скорость, рад/с)
    """
    theta, omega = state
    dtheta_dt = omega
    domega_dt = (-b * omega - Mc * np.sign(omega) - m * g * L * np.sin(theta)) / J
    return [dtheta_dt, domega_dt]

# Интервал времени и начальные условия
t_span = (0.0, 8.0)
t_eval = np.linspace(0.0, 8.0, 500)
y0 = [1.2, 0.0]  # theta(0) = 1.2 рад, omega(0) = 0.0 рад/с

# Численное интегрирование методом RK45 (dense_output=True для непрерывной интерполяции)
sol = solve_ivp(pendulum_dynamics, t_span, y0, t_eval=t_eval, method='RK45', dense_output=True)

theta_sim = sol.y[0]
omega_sim = sol.y[1]

print(f"Моделирование завершено. Конечный угол (t=8 с): {theta_sim[-1]:.4f} рад")

# =====================================================================
# 2. ПОИСК ПЕРВОЙ ТОЧКИ ОСТАНОВКИ ЗВЕНА (scipy.optimize.root)
# =====================================================================

def omega_func(t_arr):
    """Функция угловой скорости omega(t) на основе плотного вывода solve_ivp."""
    # sol.sol(t) возвращает [theta(t), omega(t)] в произвольный момент времени t
    return sol.sol(t_arr[0])[1]

# Поиск корня уравнения omega(t) = 0 в окрестности первого перехода через ноль (t0 ~ 0.6 с)
res_root = root(omega_func, x0=[0.6], method='hybr')
t_stop = res_root.x[0]
theta_stop, omega_stop = sol.sol(t_stop)

print("\n--- Результаты поиска первой точки остановки ---")
print(f"Время первой остановки t_stop: {t_stop:.4f} с")
print(f"Угловая координата theta_stop: {theta_stop:.4f} рад ({np.degrees(theta_stop):.2f} град)")
print(f"Невязка по скорости omega(t_stop): {omega_stop:.2e} рад/с")

# =====================================================================
# 3. ГРАФИЧЕСКАЯ ВИЗУАЛИЗАЦИЯ (Matplotlib)
# =====================================================================

fig, axs = plt.subplots(1, 2, figsize=(14, 5))

# График 1: Угловое перемещение и угловая скорость во времени
axs[0].plot(t_eval, theta_sim, 'b-', linewidth=2, label='Угол $\\theta(t)$, рад')
axs[0].plot(t_eval, omega_sim, 'r--', linewidth=2, label='Угловая скорость $\\omega(t)$, рад/с')
axs[0].axhline(y=0, color='black', linestyle=':', linewidth=1)
axs[0].scatter([t_stop], [theta_stop], color='green', s=70, zorder=5, label=f'Точка остановки ($t={t_stop:.2f}$ с)')
axs[0].scatter([t_stop], [0], color='orange', s=70, zorder=5, marker='x', label='$\\omega(t_{stop}) = 0$')
axs[0].set_title('Динамика свободных колебаний звена $\\theta(t)$ и $\\omega(t)$', fontsize=12)
axs[0].set_xlabel('Время $t$, с', fontsize=10)
axs[0].set_ylabel('Угол [рад] / Скорость [рад/с]', fontsize=10)
axs[0].grid(True, linestyle='--', alpha=0.7)
axs[0].legend(loc='upper right', fontsize=9)

# График 2: Фазовый портрет системы (угол vs угловая скорость)
axs[1].plot(theta_sim, omega_sim, 'purple', linewidth=2, label='Фазовая траектория')
axs[1].scatter([y0[0]], [y0[1]], color='black', s=70, zorder=5, label=f'Старт ({y0[0]}, {y0[1]})')
axs[1].scatter([theta_stop], [omega_stop], color='green', s=80, zorder=5, marker='D', 
               label=f'1-я остановка ({theta_stop:.2f}, 0.0)')
axs[1].set_title('Фазовый портрет системы $(\\theta, \\omega)$', fontsize=12)
axs[1].set_xlabel('Угол $\\theta$, рад', fontsize=10)
axs[1].set_ylabel('Угловая скорость $\\omega$, рад/с', fontsize=10)
axs[1].grid(True, linestyle='--', alpha=0.7)
axs[1].legend(loc='lower left', fontsize=9)

plt.tight_layout()
plt.show()
