import numpy as np
from skimage import io
import matplotlib.pyplot as plt

rgb_image = io.imread('/content/cat.jpg')

height, width, _ = rgb_image.shape
gray_image = np.zeros((height, width), dtype=np.uint8)

for i in range(height):
    for j in range(width):
        r, g, b = map(int, rgb_image[i, j])
        gray_image[i, j] = int((r + g + b) / 3)

fig, ax = plt.subplots(1, 2, figsize=(12,4))
ax[0].imshow(rgb_image)
ax[0].set_title(" Orginal RGB Image ")
ax[0].axis("off")
ax[1].imshow(gray_image , cmap="gray")
ax[1].set_title(" Gray Scale Image ")
ax[1].axis("off")
plt.show()