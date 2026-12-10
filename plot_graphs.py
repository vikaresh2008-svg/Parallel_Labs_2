import pandas as pd
import matplotlib.pyplot as plt

# Загружаем данные
df = pd.read_csv('omp_results.csv')

# --- График 1: Время от размера матрицы ---
plt.figure(figsize=(10, 6))
for threads in [1, 4, 8, 12]:
    subset = df[df['Threads'] == threads]
    plt.plot(subset['N'], subset['Time_s'], marker='o', label=f'{threads} потоков')

plt.title('Зависимость времени выполнения от размера матрицы')
plt.xlabel('Размер матрицы (N)')
plt.ylabel('Время (секунды)')
plt.yscale('log') # Логарифмическая шкала, так как разница огромная
plt.grid(True, which="both", ls="--")
plt.legend()
plt.savefig('time_plot.png', dpi=300, bbox_inches='tight')
plt.close()

# --- График 2: Ускорение от количества потоков (для N=2000) ---
plt.figure(figsize=(8, 5))
subset_n = df[df['N'] == 2000]
plt.plot(subset_n['Threads'], subset_n['Speedup'], marker='s', color='red', linewidth=2, label='Фактическое ускорение')

# Идеальное ускорение (линейное)
plt.plot(subset_n['Threads'], subset_n['Threads'], linestyle='--', color='gray', label='Идеальное ускорение')

plt.title('Ускорение от количества потоков (N=2000)')
plt.xlabel('Количество потоков')
plt.ylabel('Ускорение (разы)')
plt.xticks([1, 2, 4, 8, 12])
plt.grid(True, ls="--")
plt.legend()
plt.savefig('speedup_plot.png', dpi=300, bbox_inches='tight')
plt.close()

print("Графики успешно сохранены: time_plot.png и speedup_plot.png")