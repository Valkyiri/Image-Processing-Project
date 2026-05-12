dog = io.imread('dog.jpg', as_gray=True)
dog = (dog * 255).astype(np.uint8)

bright_constant = 100
bright_dog = np.zeros_like(dog)
height, width = dog.shape

for i in range(height):
    for j in range(width):
        pixel = int(dog[i, j])
        bright_value = pixel + bright_constant
        bright_dog[i, j] = min(bright_value, 255)

fig , axis=plt.subplots(1,2, figsize=(8,12))
axis[0].imshow(dog, cmap='gray')
axis[1].imshow(bright_dog, cmap='gray')
plt.show()