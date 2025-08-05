import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import matplotlib.pyplot as plt

# ====== 1. Load dataset (VD: EMNIST Letters) ======
# Dữ liệu EMNIST Letters: 26 chữ cái (nhãn 1-26)
# Có thể tải từ keras.datasets nếu muốn dùng MNIST trước
(train_images, train_labels), (test_images, test_labels) = keras.datasets.mnist.load_data()

# ---- Nếu dùng EMNIST thật thì cần tải từ scipy.io.loadmat ----

# Chuyển ảnh về dạng float & normalize
train_images = train_images.astype("float32") / 255.0
test_images = test_images.astype("float32") / 255.0

# Reshape thành (28,28,1)
train_images = np.expand_dims(train_images, -1)
test_images = np.expand_dims(test_images, -1)

# ====== 2. Xây dựng CNN model ======
num_classes = 10  # đổi thành 26 nếu là EMNIST letters

model = keras.Sequential([
    layers.Conv2D(32, (3, 3), activation="relu", input_shape=(28, 28, 1)),
    layers.MaxPooling2D((2, 2)),
    layers.Conv2D(64, (3, 3), activation="relu"),
    layers.MaxPooling2D((2, 2)),
    layers.Flatten(),
    layers.Dense(128, activation="relu"),
    layers.Dense(num_classes, activation="softmax")
])

model.compile(optimizer="adam",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])

# ====== 3. Train ======
history = model.fit(train_images, train_labels, epochs=5, validation_data=(test_images, test_labels))

# ====== 4. Evaluate ======
test_loss, test_acc = model.evaluate(test_images, test_labels)
print(f"Test accuracy: {test_acc:.4f}")

# ====== 5. Dự đoán ======
plt.imshow(test_images[0].reshape(28,28), cmap='gray')
plt.title(f"True label: {test_labels[0]}")
plt.show()

pred = model.predict(test_images[0:1])
print(f"Predicted: {np.argmax(pred)}")
