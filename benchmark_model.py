import tensorflow as tf
import numpy as np
import time

m1 = tf.keras.models.load_model('backend/ml/saved_pipeline/Config_1.keras')
m2 = tf.keras.models.load_model('backend/ml/saved_pipeline/Config_2.keras')

# Create dummy input (23 features)
X = np.random.randn(1, 23).astype(np.float32)

# Warmup
for _ in range(10):
    m1.predict(X, verbose=0)
    m2.predict(X, verbose=0)

# Benchmark
N = 100
start = time.time()
for _ in range(N):
    m1.predict(X, verbose=0)
t1 = (time.time() - start) / N * 1000

start = time.time()
for _ in range(N):
    m2.predict(X, verbose=0)
t2 = (time.time() - start) / N * 1000

print(f'Config_1: {t1:.2f} ms per inference')
print(f'Config_2: {t2:.2f} ms per inference')
print(f'Ensemble (both): {t1 + t2:.2f} ms per inference')
print(f'FPS: {1000/(t1+t2):.1f}')