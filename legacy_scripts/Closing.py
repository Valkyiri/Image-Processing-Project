closed = morphology.closing(image, stru_element)

fig, ax = plt.subplots(1, 2, figsize=(10, 10))

ax[0].imshow(image, cmap='gray')
ax[0].set_title("Original Image")
ax[0].axis('off')

ax[1].imshow(closed, cmap='gray')
ax[1].set_title("Closing Image")
ax[1].axis('off')

plt.show()