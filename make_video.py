import numpy as np
from PIL import Image, ImageDraw
import imageio

# ভিডিও সেটিংস: 9:16 ভার্টিক্যাল (Shorts/Reels সাইজ), 24 FPS, 12 সেকেন্ড
WIDTH, HEIGHT = 720, 1280
FPS = 24
DURATION = 12
TOTAL_FRAMES = FPS * DURATION
OUTPUT_FILE = "cartoon_short_12s.mp4"

writer = imageio.get_writer(OUTPUT_FILE, fps=FPS, codec="libx264", quality=8)

for frame in range(TOTAL_FRAMES):
    t = frame / FPS  # বর্তমান সময় (সেকেন্ডে)
    
    # ১. আকাশের ব্যাকগ্রাউন্ড (সময়ের সাথে হালকা রঙ পরিবর্তন)
    sky_g = int(180 + 30 * np.sin(t * 0.5))
    img = Image.new("RGB", (WIDTH, HEIGHT), (120, sky_g, 245))
    draw = ImageDraw.Draw(img)
    
    # ২. ঘুরতে থাকা সূর্য
    sun_x, sun_y = 580, 180
    draw.ellipse([sun_x - 60, sun_y - 60, sun_x + 60, sun_y + 60], fill=(255, 220, 50))
    
    # ৩. চলমান মেঘ
    cloud_x = int((frame * 3) % (WIDTH + 200)) - 100
    draw.ellipse([cloud_x, 220, cloud_x + 160, 290], fill=(255, 255, 255))
    draw.ellipse([cloud_x + 40, 190, cloud_x + 130, 270], fill=(255, 255, 255))
    
    # ৪. সবুজ মাঠ
    draw.rectangle([0, 950, WIDTH, HEIGHT], fill=(65, 175, 75))
    draw.rectangle([0, 950, WIDTH, 975], fill=(45, 145, 55))
    
    # ৫. অ্যানিমেটেড কার্টুন ক্যারেক্টার (লাফাচ্ছে ও হাত নাড়ছে)
    bounce = int(abs(np.sin(t * 5)) * 45)
    cx, cy = WIDTH // 2, 820 - bounce
    
    # শরীর ও পা
    draw.line([cx - 25, cy + 70, cx - 35, 950], fill=(40, 40, 40), width=12)
    draw.line([cx + 25, cy + 70, cx + 35, 950], fill=(40, 40, 40), width=12)
    draw.rounded_rectangle([cx - 55, cy - 30, cx + 55, cy + 80], radius=25, fill=(235, 75, 75))
    
    # হাত নাড়ানো (Wave)
    wave_y = int(np.sin(t * 10) * 35)
    draw.line([cx - 55, cy, cx - 110, cy + 30], fill=(255, 205, 170), width=12)
    draw.line([cx + 55, cy, cx + 115, cy - 40 + wave_y], fill=(255, 205, 170), width=12)
    
    # মাথা ও মুখ
    head_y = cy - 95
    draw.ellipse([cx - 60, head_y - 60, cx + 60, head_y + 60], fill=(255, 205, 170), outline=(40, 40, 40), width=4)
    
    # চোখ (মাঝে মাঝে পলক ফেলবে)
    if frame % 60 < 56:
        draw.ellipse([cx - 28, head_y - 18, cx - 12, head_y - 2], fill=(20, 20, 20))
        draw.ellipse([cx + 12, head_y - 18, cx + 28, head_y - 2], fill=(20, 20, 20))
    else:
        draw.line([cx - 28, head_y - 10, cx - 12, head_y - 10], fill=(20, 20, 20), width=4)
        draw.line([cx + 12, head_y - 10, cx + 28, head_y - 10], fill=(20, 20, 20), width=4)
        
    # হাসিমুখ
    draw.arc([cx - 25, head_y + 5, cx + 25, head_y + 35], start=0, end=180, fill=(20, 20, 20), width=4)
    
    # ফ্রেমটি ভিডিওতে যুক্ত করা
    writer.append_data(np.array(img))

writer.close()
print("12-second video generated successfully!")
