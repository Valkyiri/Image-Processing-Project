threshold = 100

for i in range(height):
    for j in range(width):
        pixel = int(dog[i, j])
        if pixel > threshold:
          complement_dog[i, j] = 255 - pixel
        else:
          complement_dog[i, j] = pixel