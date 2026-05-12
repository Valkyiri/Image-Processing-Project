from skimage import io
from skimage.transform import resize
import numpy as np
import matplotlib.pyplot as plt

img2 = io.imread('/content/danger.jpg')
img1 = io.imread('/content/Cig.jpg')

# Resize
img2 = resize(img2, img1.shape)
img2 = (img2 * 255).astype(np.uint8)

added_img = np.zeros_like(img1)
height, width, channels = img1.shape

for i in range(height):
    for j in range(width):
        for c in range(3):
            summed = int(img1[i][j][c]) + int(img2[i][j][c])
            added_img[i][j][c] = min(summed, 255)

# Display
fig, axis = plt.subplots(1, 3, figsize=(8, 12))
axis[0].imshow(img1); axis[0].set_title("Cigarette"); axis[0].axis("off")
axis[1].imshow(img2); axis[1].set_title("Danger!"); axis[1].axis("off")
axis[2].imshow(added_img); axis[2].set_title("Warning"); axis[2].axis("off")
plt.show()