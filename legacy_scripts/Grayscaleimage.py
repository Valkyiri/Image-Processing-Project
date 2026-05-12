three_gray_img = np.array([
    [0, 0, 50, 100 , 150, 50, 0],
    [0, 0, 0, 0, 0, 100, 0],
    [0, 0, 0, 0, 0, 50, 0],
    [0, 0, 50, 100, 150, 200, 0],
    [0, 0, 0, 0, 0, 50, 0],
    [0, 0, 0, 0, 0, 100, 0],
    [0, 0, 50, 100 , 150, 50, 0]], dtype=np.uint8)

plt.imshow(three_gray_img, cmap='gray')
#plt.imshow(three_gray_img) # default cmap='viridis'
plt.axis('off')
plt.title('Digit Three grayscale Image')
plt.colorbar()
plt.show()