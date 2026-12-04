
from PIL import Image, ImageDraw
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Create high-resolution logo
image = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))

draw = ImageDraw.Draw(image)

background = "#0F172A"
primary = "#8AE0E3"

# Rounded background
draw.rounded_rectangle(
    (25, 25, 999, 999),
    radius=210,
    fill=background,
    outline="#334155",
    width=12
)

# House roof
draw.line(
    [(200, 460), (512, 190), (824, 460)],
    fill=primary,
    width=45,
    joint="curve"
)

# House walls
draw.line(
    [(275, 420), (275, 815),
     (749, 815), (749, 420)],
    fill=primary,
    width=45,
    joint="curve"
)

# Rupee symbol
draw.line(
    [(410, 445), (625, 445)],
    fill=primary,
    width=32
)

draw.line(
    [(410, 515), (625, 515)],
    fill=primary,
    width=32
)

draw.arc(
    (345, 445, 600, 640),
    start=270,
    end=90,
    fill=primary,
    width=32
)

draw.line(
    [(472, 640), (410, 640), (610, 775)],
    fill=primary,
    width=32,
    joint="curve"
)

# Resize for smooth edges
image = image.resize(
    (512, 512),
    Image.Resampling.LANCZOS
)

# Save PNG logo
image.save(BASE_DIR / "RentEase.png")

# Save Windows application icon
image.save(
    BASE_DIR / "RentEase.ico",
    format="ICO",
    sizes=[
        (16, 16),
        (32, 32),
        (48, 48),
        (64, 64),
        (128, 128),
        (256, 256)
    ]
)

print("RentEase logo created successfully!")
print("RentEase.png created")
print("RentEase.ico created")
