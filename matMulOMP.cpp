#include <cstdlib>
#include <iostream>
#include <iomanip>
#include <fstream>
#include <cmath>
#include <string>
#include <omp.h>

using namespace std;

void save_matrix(const float* mat, int n, const string& filename) {
    ofstream f(filename);
    if (!f.is_open()) {
        cerr << "Cannot open file " << filename << endl;
        exit(1);
    }
    f << n << "\n";
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            f << mat[i * n + j] << " ";
        }
        f << "\n";
    }
    f.close();
}

int main(int argc, char *argv[])
{
    if (argc < 2 || argc > 3) {
        cout << "Usage: " << argv[0] << " <N> [threads]" << endl;
        cout << "  N - size of square matrix" << endl;
        cout << "  threads - number of OpenMP threads (default: max available)" << endl;
        return -1;
    }
    
    const int N = atoi(argv[1]);
    int num_threads = (argc == 3) ? atoi(argv[2]) : omp_get_max_threads();
    omp_set_num_threads(num_threads);

    cout << "Initializing N=" << N << " with " << num_threads << " threads..." << endl;
    
    float *A = new float[N*N];
    float *B = new float[N*N];
    float *C = new float[N*N];
    
    // Инициализация (как в л/р №1)
    for (int i=0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            A[i*N + j] = (i+1) * (j+1);
            B[i*N + j] = (i+1) + 2*(j+1);
        }
    }
    
    cout << "Begin calculating..." << endl;
    
    double wtime = omp_get_wtime();
    
    // 1. Транспонируем матрицу B для быстрого доступа к памяти (в кэш)
    float* B_T = new float[N * N];
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            B_T[i * N + j] = B[j * N + i]; // Транспонирование
        }
    }

    // 2. Параллельное перемножение матриц (теперь внутренний цикл k бежит по памяти линейно!)
#pragma omp parallel for collapse(2) shared(A, B_T, C)
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++) {
            float sum = 0.0f;
            for (int k = 0; k < N; k++) {
                // Умножаем A на ТРАНСПОНИРОВАННУЮ B
                sum += A[i * N + k] * B_T[j * N + k];
            }
            C[i * N + j] = sum;
        }
    }

    // Не забудь освободить память в конце (найди `delete [] A;` и добавь рядом)
    delete[] B_T;
    
    wtime = omp_get_wtime() - wtime;
    
    // Расчет GFLOPS: N^3 операций умножения и N^3 сложений = 2*N^3
    double ops = 2.0 * N * N * N;
    double gflops = ops / (wtime * 1e9);
    
    cout << fixed << setprecision(4);
    cout << "Elapsed time: " << wtime << " seconds" << endl;
    cout << "Performance:  " << gflops << " GFLOPS" << endl;
    
    // Сохранение матриц для верификации
    save_matrix(A, N, "matrix_A_" + to_string(N) + ".txt");
    save_matrix(B, N, "matrix_B_" + to_string(N) + ".txt");
    save_matrix(C, N, "matrix_C_" + to_string(N) + ".txt");
    cout << "Matrices saved for verification." << endl;
    
    delete [] A;
    delete [] B;
    delete [] C;
    
    return 0;
}