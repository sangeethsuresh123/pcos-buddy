import tensorflow as tf
m1 = tf.keras.models.load_model('backend/ml/saved_pipeline/Config_1.keras')
m2 = tf.keras.models.load_model('backend/ml/saved_pipeline/Config_2.keras')
print('Config_1 params:', m1.count_params())
print('Config_2 params:', m2.count_params())
print('Total params:', m1.count_params() + m2.count_params())
print('Config_1 size:', 98, 'KB')
print('Config_2 size:', 284, 'KB')