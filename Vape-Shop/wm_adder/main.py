import os
from PIL import Image, ImageDraw, ImageFont

INPUT_FOLDER = "C:/xampp/htdocs/tg_bot_shop/project/website/data/images/pods"
OUTPUT_FOLDER = "output"
WATERMARK_TEXT = "Cloud Zone"
FONT_PATH = "RBI.ttf"
FONT_SIZE = 30
OPACITY = 128
SPACING = 40

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def add_tiled_watermark(image_path):
    base = Image.open(image_path).convert("RGBA")
    width, height = base.size

    watermark_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(watermark_layer)
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

    text_bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]

    step_x = text_width + SPACING
    step_y = text_height + SPACING

    for y in range(0, height, step_y):
        for x in range(0, width, step_x):
            draw.text(
                (x, y),
                WATERMARK_TEXT,
                font=font,
                fill=(255, 255, 255, OPACITY)
            )

    combined = Image.alpha_composite(base, watermark_layer)

    output_path = os.path.join(
        OUTPUT_FOLDER,
        os.path.basename(image_path)
    )
    combined.convert("RGB").save(output_path)

def process_folder():
    for filename in os.listdir(INPUT_FOLDER):
        if filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            add_tiled_watermark(os.path.join(INPUT_FOLDER, filename))

if __name__ == "__main__":
    process_folder()