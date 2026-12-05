# Copyright (c) 2025 AnonymousX1025
# Licensed under the MIT License.
# This file is part of AnonXMusic

import os
import aiohttp
from PIL import (Image, ImageDraw, ImageEnhance,
                 ImageFilter, ImageFont, ImageOps)

from anony import config
from anony.helpers import Track


class Thumbnail:
    def __init__(self):
        # சென்டர் பேனர் சைஸ் (Width: 1040, Height: 480)
        self.rect = (1040, 480) 
        self.fill = (255, 255, 255)
        self.accent_color = (0, 255, 128) # நியான் மின்ட் கிரீன்
        self.mask = Image.new("L", self.rect, 0)
        self.font1 = ImageFont.truetype("anony/helpers/Raleway-Bold.ttf", 34) # டைட்டில் சைஸ்
        self.font2 = ImageFont.truetype("anony/helpers/Inter-Light.ttf", 22)  # சப்-டைட்டில் சைஸ்
        self.session: aiohttp.ClientSession | None = None

    async def start(self) -> None:
        self.session = aiohttp.ClientSession()
        
    async def close(self) -> None:
        await self.session.close()

    async def save_thumb(self, output_path: str, url: str) -> str:
        async with self.session.get(url) as resp:
            with open(output_path, "wb") as f: 
                f.write(await resp.read())
        return output_path

    async def generate(self, song: Track, size=(1280, 720)) -> str:
        try:
            temp = f"cache/temp_{song.id}.jpg"
            output = f"cache/{song.id}.png"
            if os.path.exists(output):
                return output

            await self.save_thumb(temp, song.thumbnail)
            thumb = Image.open(temp).convert("RGBA").resize(
                size, Image.Resampling.LANCZOS,
            )
            
            # 1. பேக்கிரவுண்ட் ரொம்ப இருட்டாக இல்லாமல், லேசான பிளர் மற்றும் பிரைட்னஸ் கூட்டி அமைக்கப்பட்டுள்ளது
            blur = thumb.filter(ImageFilter.GaussianBlur(30))
            image = ImageEnhance.Brightness(blur).enhance(0.4) # பிளாக் குறைக்கப்பட்டுள்ளது

            # 2. லைட்டான ஷேடோ ஓவர்லே (டெக்ஸ்ட் தெரிய மட்டும்)
            gradient = Image.new("RGBA", size, (0, 0, 0, 0))
            g_draw = ImageDraw.Draw(gradient)
            for y in range(size[1]):
                alpha = int((y / size[1]) ** 2 * 140)
                g_draw.line([(0, y), (size[0], y)], fill=(0, 0, 0, alpha))
            image = Image.alpha_composite(image, gradient)

            # 3. மெயின் சென்டர் இமேஜ் (Full Song Thumbnail in Center)
            _rect = ImageOps.fit(
                thumb, self.rect,
                method=Image.LANCZOS, centering=(0.5, 0.5),
            )
            
            # சுற்றிலும் பார்டர் பாக்ஸ் (Border Line Box around the image)
            box_image = Image.new("RGBA", size, (0, 0, 0, 0))
            b_draw = ImageDraw.Draw(box_image)
            # மெயின் இமேஜைச் சுற்றியுள்ள அவுட்லைன் பாக்ஸ்
            b_draw.rounded_rectangle(
                (118, 28, 122 + self.rect[0], 32 + self.rect[1]),
                radius=28, outline=(255, 255, 255, 120), width=3
            )
            image = Image.alpha_composite(image, box_image)

            # கர்வ்டு கார்னர் மாஸ்க்
            ImageDraw.Draw(self.mask).rounded_rectangle(
                (0, 0, self.rect[0], self.rect[1]),
                radius=25,
                fill=255,
            )
            _rect.putalpha(self.mask)
            
            # இமேஜை சென்டராக பேஸ்ட் செய்வது (X: 120, Y: 30)
            image.paste(_rect, (120, 30), _rect)

            draw = ImageDraw.Draw(image)
            
            # 4. ஸ்டைலிஷ் டெக்ஸ்ட் & செகண்ட் லைன் இன்போ
            title_text = song.title[:45] + "..." if len(song.title) > 45 else song.title
            info_text = f"🎵 {song.channel_name[:25]}  •  👁️ {song.view_count} Views"
            
            # டைட்டில் மற்றும் ஷேடோ (Y Position 545)
            draw.text((122, 547), title_text, font=self.font1, fill=(0, 0, 0, 180))
            draw.text((120, 545), title_text, font=self.font1, fill=self.fill)
            
            # செகண்ட் லைன் (চேனல் மற்றும் வியூஸ் விவரங்கள்)
            draw.text((120, 595), info_text, font=self.font2, fill=(210, 210, 210))

            # 5. மியூசிக் ப்ரோக்ரெஸ் பார் (கீழே நேர்த்தியாக)
            bar_y = 650
            draw.line([(120, bar_y), (1160, bar_y)], fill=(255, 255, 255, 50), width=8, joint="curve")
            
            # நியோன் ப்ரோக்ரெஸ் பார் (40% ஓடியது போல)
            draw.line([(120, bar_y), (520, bar_y)], fill=self.accent_color, width=8, joint="curve")
            
            # ப்ரோக்ரெஸ் பார் டாட்
            draw.ellipse([(513, bar_y - 5), (527, bar_y + 5)], fill=(255, 255, 255))

            # 6. டைமிங்ஸ் (Duration & Current time)
            draw.text((120, 670), "01:20", font=self.font2, fill=(180, 180, 180))
            draw.text((1125, 670), song.duration, font=self.font2, fill=(180, 180, 180))

            image.save(output)
            try: os.remove(temp)
            except Exception: pass
            return output
        except Exception:
            return config.YOUTUBE_IMG_URL
