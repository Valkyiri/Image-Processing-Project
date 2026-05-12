from skimage import io, filters
import matplotlib.pyplot as plt

# Read image
img = io.imread("cat.jpg", as_gray=True)

# Compute threshold
T = filters.threshold_otsu(img)

# Apply threshold
binary = img >= T

# Display
fig, ax = plt.subplots(1, 3, figsize=(16, 4))

ax[0].imshow(img, cmap="gray")
ax[0].set_title("Original")

ax[1].hist(img.ravel(), bins=256)
ax[1].axvline(T, color='red')
ax[1].set_title(f"Histogram (T = {T:.2f})")

ax[2].imshow(binary, cmap="gray")
ax[2].set_title("Binary Image")

plt.show()