import numpy as np
from skimage import io, morphology
import matplotlib.pyplot as plt

# Read image
image = io.imread('/content/error.jpg', as_gray=True)

# Structuring element (5x5)
stru_element = np.ones((5, 5), dtype=np.uint8)

# Apply dilation
dilated = morphology.dilation(image, stru_element)

# Display
fig, ax = plt.subplots(1, 2, figsize=(10, 10))

ax[0].imshow(image, cmap='gray')
ax[0].set_title("Original Image")
ax[0].axis('off')

ax[1].imshow(dilated, cmap='gray')
ax[1].set_title("Dilation Image")
ax[1].axis('off')

plt.show()