import discord
from discord.ext import commands
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
import random
import os
WIDTH  = 192
HEIGHT = 63
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="tr!", intents=intents)
def place_on_canvas(img):
    canvas = Image.new("L", (WIDTH, HEIGHT), 255)
    canvas.paste(
        img,
        ((WIDTH - img.width) // 2, (HEIGHT - img.height) // 2)
    )
    return canvas


def prepare_image(path):
    img = Image.open(path).convert("L")

    if img.width <= WIDTH and img.height <= HEIGHT:
        img = ImageEnhance.Contrast(img).enhance(1.6)
        img = img.point(lambda x: 255 if x > 140 else 0)
        return place_on_canvas(img)

    if img.height > img.width:
        new_h = HEIGHT
        new_w = int(img.width * HEIGHT / img.height)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        img = ImageEnhance.Contrast(img).enhance(2.0)
        img = img.filter(ImageFilter.SHARPEN)
        img = img.point(lambda x: 255 if x > 150 else 0)
        return place_on_canvas(img)

    img = img.resize((WIDTH, HEIGHT), Image.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(2.0)
    img = img.filter(ImageFilter.SHARPEN)
    return img.point(lambda x: 255 if x > 150 else 0)


def image_to_hex(img, hex_out):
    px = img.load()
    out = []

    for y in range(HEIGHT):
        b = n = 0
        for x in range(WIDTH):
            b = (b << 1) | (1 if px[x, y] == 0 else 0)
            n += 1
            if n == 8:
                out.append(f"{b:02X}")
                b = n = 0

    with open(hex_out, "w") as f:
        f.write(" ".join(out))

    return out


def hex_to_preview(hex_list, preview_out):
    data = bytes(int(h, 16) for h in hex_list)
    bits = [(b >> i) & 1 for b in data for i in range(7, -1, -1)]
    img = (1 - np.array(bits[:WIDTH * HEIGHT], np.uint8)) * 255
    img = img.reshape((HEIGHT, WIDTH))

    Image.fromarray(img, "L") \
        .resize((WIDTH * 2, HEIGHT * 2), Image.NEAREST) \
        .save(preview_out)


@bot.command(name="p2b")
async def p2b(ctx):
    if not ctx.message.attachments:
        return

    att = ctx.message.attachments[0]
    if not att.filename.lower().endswith((".png",".jpg", ".jpeg", ".webp", ".bmp")):
        return "'Ảnh không phù hợp,hãy gửi .png hay .jpg hay .jpeg'"

    RID = random.randint(100000, 999999)
    img_path = f"input_{RID}.png"
    hex_out = f"outputhex_{RID}.txt"
    preview_out = f"preview_{RID}.png"

    await att.save(img_path)

    img = prepare_image(img_path)
    hex_list = image_to_hex(img, hex_out)
    hex_to_preview(hex_list, preview_out)

    await ctx.send(
        files=[
            discord.File(hex_out),
            discord.File(preview_out)
        ]
    )

    os.remove(img_path)
    os.remove(hex_out)
    os.remove(preview_out)


bot.run("TOKEN HERE")
