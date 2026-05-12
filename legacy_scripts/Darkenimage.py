dark_constant = 50
dark_dog = np.zeros_like(dog)

for i in range(height):
    for j in range(width):
        pixel = int(dog[i, j])
        dark_value = pixel - dark_constant
        dark_dog[i, j] = max(dark_value, 0)