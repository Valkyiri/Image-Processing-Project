complement_dog = np.zeros_like(dog)

for i in range(height):
    for j in range(width):
        pixel = int(dog[i, j])
        complement_dog[i, j] = 255 - pixel