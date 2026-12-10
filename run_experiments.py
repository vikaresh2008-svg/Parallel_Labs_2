import subprocess
import csv
import re
import time

# Размеры матриц и количество потоков для тестов
sizes = [200, 400, 800, 1200, 1600, 2000]
threads_list = [1, 2, 4, 8, 12] # 12 - макс для i5-13420H

results = []

print("Starting OpenMP experiments...")
print("-" * 60)
print(f"{'N':>5} | {'Threads':>7} | {'Time (s)':>10} | {'GFLOPS':>10} | {'Speedup':>8}")
print("-" * 60)

# Чтобы найти ускорение, сначала запустим базовый замер на 1 потоке
baseline_times = {}

for N in sizes:
    for T in threads_list:
        # Запуск C++ программы
        cmd = ["./matMulOMP.exe", str(N), str(T)]
        try:
            process = subprocess.run(cmd, capture_output=True, text=True, check=True)
            output = process.stdout
        except subprocess.CalledProcessError as e:
            print(f"Error running for N={N}, T={T}: {e}")
            continue
            
        # Парсинг вывода
        time_match = re.search(r"Elapsed time: ([\d\.]+) seconds", output)
        gflops_match = re.search(r"Performance:\s+([\d\.]+) GFLOPS", output)
        
        if time_match and gflops_match:
            elapsed = float(time_match.group(1))
            gflops = float(gflops_match.group(1))
            
            if T == 1:
                baseline_times[N] = elapsed
                
            speedup = baseline_times[N] / elapsed if T in threads_list and N in baseline_times else 0.0
            
            print(f"{N:>5} | {T:>7} | {elapsed:>10.4f} | {gflops:>10.2f} | {speedup:>8.2f}x")
            
            results.append({
                "N": N,
                "Threads": T,
                "Time_s": elapsed,
                "GFLOPS": gflops,
                "Speedup": round(speedup, 2)
            })
            
            # Верификация (вызываем только для 1 потока и 8 потоков, чтобы не тратить много времени)
            if T == 1 or T == 8:
                try:
                    subprocess.run(["python", "verify.py", str(N)], check=True, capture_output=True)
                except subprocess.CalledProcessError:
                    print(f"  [ВНИМАНИЕ] Верификация не пройдена для N={N}, T={T}")
        
        # Небольшая пауза, чтобы ОС остыла
        time.sleep(1)

# Сохранение в CSV
with open("omp_results.csv", "w", newline='') as f:
    writer = csv.DictWriter(f, fieldnames=["N", "Threads", "Time_s", "GFLOPS", "Speedup"])
    writer.writeheader()
    writer.writerows(results)

print("-" * 60)
print("Experiments finished! Results saved to omp_results.csv")