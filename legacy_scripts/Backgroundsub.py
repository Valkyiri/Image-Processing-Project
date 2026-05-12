from skimage import io
from skimage.transform import resize
import numpy as np
import matplotlib.pyplot as plt

img2 = io.imread('/content/pic1.jfif')
img1 = io.imread('/content/pic2.jfif')

img2 = resize(img2, img1.shape)
img2 = (img2 * 255).astype(np.uint8)

subtracted1_img = np.zeros_like(img1)
subtracted2_img = np.zeros_like(img1)

height, width, channels = img1.shape

# img1 - img2
for i in range(height):
    for j in range(width):
        for c in range(3):
            subtract = int(img1[i][j][c]) - int(img2[i][j][c])
            subtracted1_img[i][j][c] = max(subtract, 0)

# img2 - img1
for i in range(height):
    for j in range(width):
        for c in range(3):
            subtract = int(img2[i][j][c]) - int(img1[i][j][c])
            subtracted2_img[i][j][c] = max(subtract, 0)

# Display
fig, axis = plt.subplots(2, 2, figsize=(8, 4))
axis[0][0].imshow(img1); axis[0][0].set_title("Image 1"); axis[0][0].axis("off")
axis[0][1].imshow(img2); axis[0][1].set_title("Image 2"); axis[0][1].axis("off")
axis[1][0].imshow(subtracted1_img); axis[1][0].set_title("Difference"); axis[1][0].axis("off")
axis[1][1].imshow(subtracted2_img); axis[1][1].set_title("Difference"); axis[1][1].axis("off")
plt.show()