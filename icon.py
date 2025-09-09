from PIL import Image

# Open image
img = Image.open("ai-logo.png")

# Resize to 100x100
img_resized = img.resize((48, 48))

# Save as ICO format
img_resized.save("icon.ico", format="ICO")

print("✅ Image successfully converted to .ico")
