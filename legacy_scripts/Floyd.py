from PIL import Image

img = Image.open('cat.jpg')

# Convert to binary using dithering
dithered = img.convert('1', dither=Image.FLOYDSTEINBERG)

dithered.show()