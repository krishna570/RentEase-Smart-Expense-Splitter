from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

BASE = Path(__file__).resolve().parent

image = Image.new("RGB", (404, 772), "#0F172A")
draw = ImageDraw.Draw(image)

logo = Image.open(BASE / "RentEase.png").convert("RGBA")
logo = logo.resize((230, 230), Image.Resampling.LANCZOS)

image.paste(logo, (87, 150), logo)

title_font = ImageFont.truetype("segoeuib.ttf", 45)
small_font = ImageFont.truetype("segoeui.ttf", 22)

draw.text((202, 420), "RentEase",
          font=title_font, fill="#8AE0E3", anchor="mm")

draw.text((202, 475), "Split Smart. Live Easy.",
          font=small_font, fill="#94A3B8", anchor="mm")

draw.text((202, 710), "VERSION 1.0.0",
          font=small_font, fill="#64748B", anchor="mm")

image.save(BASE / "Installer_Banner.png")

print("Installer branding created successfully!")
