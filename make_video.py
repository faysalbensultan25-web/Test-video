 import numpy as np
from PIL import Image, ImageDraw
import imageio
import wave
import subprocess
import math

# ১. ভিডিও সেটিংস: 30 সেকেন্ড, 24 FPS, 9:16 ভার্টিক্যাল
WIDTH, HEIGHT = 720, 1280
FPS = 24
DURATION = 30
TOTAL_FRAMES = FPS * DURATION
VIDEO_NO_AUDIO = "temp_mim_rafi.mp4"
AUDIO_FILE = "temp_mim_rafi.wav"
FINAL_OUTPUT = "mim_rafi_village_30s.mp4"

# ২. অডিও তৈরি: মিষ্টি কার্টুন মিউজিক + পানির শব্দ + খুশির সাউন্ড
SAMPLE_RATE = 44100
t_audio = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)

# গ্রাম্য ও প্রাণবন্ত মেলোডি
notes = [392.00, 440.00, 523.25, 587.33, 659.25, 523.25, 440.00, 392.00]
melody = np.zeros_like(t_audio)
beat_dur = 0.45
for i in range(int(DURATION / beat_dur)):
    s = int(i * beat_dur * SAMPLE_RATE)
    e = min(len(t_audio), int((i + 1) * beat_dur * SAMPLE_RATE))
    freq = notes[i % len(notes)]
    seg_t = t_audio[s:e] - (i * beat_dur)
    env = np.exp(-3.5 * seg_t)
    melody[s:e] = 0.22 * env * (np.sin(2 * np.pi * freq * seg_t) + 0.3 * np.sin(4 * np.pi * freq * seg_t))

# সাউন্ড ইফেক্ট (১৩-১৮ সেকেন্ডে পানি ঢালার ঝিরঝির শব্দ, ২০ সেকেন্ডে ম্যাজিক পপ)
sfx = np.zeros_like(t_audio)
water_s, water_e = int(13.5 * SAMPLE_RATE), int(18.5 * SAMPLE_RATE)
noise = np.random.uniform(-1, 1, water_e - water_s)
sfx[water_s:water_e] += 0.12 * noise * np.sin(np.linspace(0, np.pi, water_e - water_s))

# ২০ সেকেন্ডে গাছ সতেজ হওয়ার ম্যাজিক সাউন্ড
pop_s, pop_e = int(20.0 * SAMPLE_RATE), int(21.0 * SAMPLE_RATE)
pop_t = np.linspace(0, 1.0, pop_e - pop_s)
sfx[pop_s:pop_e] += 0.3 * np.exp(-4 * pop_t) * np.sin(2 * np.pi * (400 + 600 * pop_t) * pop_t)

final_audio = np.clip(melody + sfx, -1.0, 1.0)
with wave.open(AUDIO_FILE, "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes((final_audio * 32767).astype(np.int16).tobytes())

# ৩. ৩ডি-স্টাইল সফট শেডিং ও গ্রাম্য দৃশ্য আঁকার ফাংশন
def draw_banana_tree(draw, x, y, scale=1.0, sway=0):
    # গাছের কাণ্ড
    w = int(22 * scale)
    h = int(260 * scale)
    draw.rectangle([x - w//2, y - h, x + w//2, y], fill=(85, 140, 55))
    draw.rectangle([x, y - h, x + w//2, y], fill=(65, 115, 40))
    # কলাপাতা
    top_y = y - h
    for angle, length in [(-150, 170), (-30, 170), (-120, 150), (-60, 150), (-90, 130)]:
        rad = math.radians(angle + sway)
        ex = x + int(math.cos(rad) * length * scale)
        ey = top_y + int(math.sin(rad) * length * scale)
        draw.polygon([(x, top_y), ((x+ex)//2, (top_y+ey)//2 - int(25*scale)), (ex, ey), ((x+ex)//2, (top_y+ey)//2 + int(25*scale))], fill=(50, 170, 60))

def draw_mim(draw, x, y, t, happy=False, watering=False):
    bounce = int(abs(math.sin(t * 7)) * 22) if happy else int(abs(math.sin(t * 2.5)) * 5)
    cy = y - bounce
    # পা
    draw.line([x - 16, cy + 55, x - 18, y + 115], fill=(245, 190, 155), width=11)
    draw.line([x + 16, cy + 55, x + 18, y + 115], fill=(245, 190, 155), width=11)
    # গোলাপি ফ্রক (Pink Dress) + 3D শেডিং
    draw.polygon([(x - 28, cy - 20), (x + 28, cy - 20), (x + 52, cy + 65), (x - 52, cy + 65)], fill=(255, 105, 165))
    draw.polygon([(x, cy - 20), (x + 28, cy - 20), (x + 52, cy + 65), (x, cy + 65)], fill=(235, 80, 145))
    # দুই ঝুঁটি (Two Ponytails)
    hy = cy - 68
    sway = int(math.sin(t * 6) * 8)
    draw.ellipse([x - 75, hy - 35 + sway, x - 35, hy + 15 + sway], fill=(35, 25, 25))
    draw.ellipse([x + 35, hy - 35 - sway, x + 75, hy + 15 - sway], fill=(35, 25, 25))
    draw.ellipse([x - 45, hy - 42, x + 45, hy + 42], fill=(255, 205, 170))
    # চুল (Bangs)
    draw.pieslice([x - 46, hy - 44, x + 46, hy + 20], 180, 360, fill=(35, 25, 25))
    # বড় মিষ্টি চোখ
    draw.ellipse([x - 24, hy - 10, x - 8, hy + 8], fill=(25, 25, 25))
    draw.ellipse([x + 8, hy - 10, x + 24, hy + 8], fill=(25, 25, 25))
    draw.ellipse([x - 20, hy - 7, x - 14, hy - 1], fill=(255, 255, 255))
    draw.ellipse([x + 12, hy - 7, x + 18, hy - 1], fill=(255, 255, 255))
    # মুখের অভিব্যক্তি
    if happy:
        draw.pieslice([x - 18, hy + 8, x + 18, hy + 30], 0, 180, fill=(220, 60, 80))
    else:
        draw.arc([x - 14, hy + 12, x + 14, hy + 26], 0, 180, fill=(60, 30, 30), width=3)
    # হাত ও পানির পাত্র
    if watering:
        draw.line([x + 25, cy - 5, x + 65, cy + 10], fill=(255, 205, 170), width=10)
        draw.rounded_rectangle([x + 55, cy - 5, x + 95, cy + 30], radius=8, fill=(70, 180, 240))
    else:
        wave = int(math.sin(t * 8) * 20) if happy else 0
        draw.line([x - 28, cy - 5, x - 55, cy + 25 - wave], fill=(255, 205, 170), width=10)
        draw.line([x + 28, cy - 5, x + 55, cy + 25 - wave], fill=(255, 205, 170), width=10)

def draw_rafi(draw, x, y, t, happy=False, tilt=0):
    bounce = int(abs(math.sin(t * 6.5 + 1)) * 25) if happy else int(abs(math.sin(t * 3)) * 5)
    cy = y - bounce
    # পা ও নীল শর্টস (Blue Shorts)
    draw.line([x - 16, cy + 50, x - 20, y + 115], fill=(240, 185, 150), width=11)
    draw.line([x + 16, cy + 50, x + 20, y + 115], fill=(240, 185, 150), width=11)
    draw.rectangle([x - 32, cy + 25, x + 32, cy + 62], fill=(45, 105, 215))
    # হলুদ টি-শার্ট (Yellow T-shirt)
    draw.rounded_rectangle([x - 35, cy - 28 + tilt, x + 35, cy + 32 + tilt], radius=12, fill=(255, 210, 40))
    # মাথা ও চুল
    hy = cy - 72 + tilt
    draw.ellipse([x - 44, hy - 42, x + 44, hy + 42], fill=(250, 195, 160))
    draw.pieslice([x - 45, hy - 46, x + 45, hy + 10], 180, 360, fill=(30, 25, 25))
    # চোখ
    draw.ellipse([x - 23, hy - 10, x - 7, hy + 8], fill=(25, 25, 25))
    draw.ellipse([x + 7, hy - 10, x + 23, hy + 8], fill=(25, 25, 25))
    draw.ellipse([x - 19, hy - 7, x - 13, hy - 1], fill=(255, 255, 255))
    draw.ellipse([x + 11, hy - 7, x + 17, hy - 1], fill=(255, 255, 255))
    # হাসি
    if happy:
        draw.pieslice([x - 20, hy + 8, x + 20, hy + 32], 0, 180, fill=(220, 60, 80))
    else:
        draw.arc([x - 15, hy + 10, x + 15, hy + 26], 0, 180, fill=(60, 30, 30), width=3)
    # হাত
    wave = int(math.cos(t * 8) * 25) if happy else 0
    draw.line([x - 35, cy - 10 + tilt, x - 65, cy + 20 - wave], fill=(250, 195, 160), width=10)
    draw.line([x + 35, cy - 10 + tilt, x + 65, cy + 20 - wave], fill=(250, 195, 160), width=10)

# ৪. ফ্রেম রেন্ডার লুপ
writer = imageio.get_writer(VIDEO_NO_AUDIO, fps=FPS, codec="libx264", quality=8)

for frame in range(TOTAL_FRAMES):
    t = frame / FPS
    img = Image.new("RGB", (WIDTH, HEIGHT), (135, 215, 255))
    draw = ImageDraw.Draw(img)

    # উষ্ণ সূর্যের আলো (Soft Lighting)
    draw.ellipse([500, 60, 660, 220], fill=(255, 245, 160))
    draw.ellipse([520, 80, 640, 200], fill=(255, 225, 70))

    # সাদা মেঘ
    cx1 = int((frame * 1.5) % (WIDTH + 200)) - 100
    draw.ellipse([cx1, 150, cx1 + 170, 215], fill=(255, 255, 255))
    draw.ellipse([cx1 + 40, 125, cx1 + 130, 195], fill=(255, 255, 255))

    # দূরের সবুজ গ্রাম ও বাঁশঝাড়/গাছপালা
    draw.ellipse([-100, 680, 450, 920], fill=(95, 185, 85))
    draw.ellipse([300, 660, 850, 920], fill=(80, 170, 75))

    # কলাগাছ (Banana Trees)
    sway = math.sin(t * 2) * 4
    draw_banana_tree(draw, 110, 820, scale=1.05, sway=sway)
    draw_banana_tree(draw, 610, 810, scale=0.95, sway=-sway)

    # গ্রামের মাটির ঘর (পটভূমিতে)
    draw.rectangle([250, 700, 470, 820], fill=(225, 195, 155))
    draw.polygon([(230, 700), (360, 620), (490, 700)], fill=(175, 125, 75))

    # রোদেলা গ্রামের উঠান (Sunny Courtyard)
    draw.rectangle([0, 810, WIDTH, HEIGHT], fill=(230, 195, 140))
    draw.ellipse([-80, 830, WIDTH + 80, HEIGHT + 100], fill=(215, 175, 120))

    # মাঝখানে মাটির টব ও ছোট চারাগাছ (0-20s নেতিয়ে পড়া, 20-30s সতেজ)
    pot_x, pot_y = WIDTH // 2, 1040
    draw.polygon([(pot_x - 42, pot_y - 45), (pot_x + 42, pot_y - 45), (pot_x + 30, pot_y + 15), (pot_x - 30, pot_y + 15)], fill=(195, 95, 55))
    
    if t < 20.0:
        # নেতিয়ে পড়া চারাগাছ (Wilted Plant)
        draw.arc([pot_x - 5, pot_y - 95, pot_x + 45, pot_y - 35], 180, 320, fill=(110, 150, 60), width=7)
        draw.ellipse([pot_x + 25, pot_y - 85, pot_x + 50, pot_y - 70], fill=(130, 165, 65))
    else:
        # সতেজ হয়ে ওঠা চারাগাছ ও ফুল!
        grow = min(1.0, (t - 20.0) / 1.5)
        stem_top = pot_y - 45 - int(75 * grow)
        draw.line([pot_x, pot_y - 45, pot_x, stem_top], fill=(45, 175, 55), width=8)
        draw.ellipse([pot_x - 35, stem_top + 15, pot_x, stem_top + 35], fill=(60, 195, 70))
        draw.ellipse([pot_x, stem_top + 10, pot_x + 35, stem_top + 30], fill=(60, 195, 70))
        # সুন্দর লাল-হলুদ ফুল
        draw.ellipse([pot_x - 18, stem_top - 18, pot_x + 18, stem_top + 18], fill=(255, 80, 100))
        draw.ellipse([pot_x - 8, stem_top - 8, pot_x + 8, stem_top + 8], fill=(255, 225, 50))

    # চরিত্রদের অ্যানিমেশন (গল্প অনুযায়ী)
    if t < 10.0:
        # দৃশ্য ১: মিম ও রাফি চারাগাছ দেখছে
        draw_mim(draw, 210, 920, t, happy=False)
        draw_rafi(draw, 510, 920, t, happy=False)
    elif t < 20.0:
        # দৃশ্য ২: রাফি মজার ভঙ্গিতে দৌড়ে আসে, মিম পানি দেয়
        rafi_x = 510 - int(math.sin((t - 10) * 1.5) * 40)
        tilt = int(math.sin(t * 12) * 8) if 10 <= t <= 13 else 0
        draw_mim(draw, 235, 920, t, happy=False, watering=(t >= 13.5))
        draw_rafi(draw, rafi_x, 920, t, happy=True, tilt=tilt)
        # পানির ফোঁটা পড়া (13.5s - 18.5s)
        if 13.5 <= t <= 18.5:
            for drop in range(5):
                dy = pot_y - 110 + int(((frame * 12 + drop * 20) % 75))
                draw.ellipse([pot_x - 10 + drop * 4, dy, pot_x - 4 + drop * 4, dy + 10], fill=(80, 195, 255))
    else:
        # দৃশ্য ৩: গাছ সতেজ হওয়ায় মিম ও রাফি খুশিতে লাফাচ্ছে
        draw_mim(draw, 210, 920, t, happy=True)
        draw_rafi(draw, 510, 920, t, happy=True)

    # রঙিন প্রজাপতি (Colorful Butterfly) উড়ছে
    bx = WIDTH // 2 + int(math.sin(t * 2.2) * 210)
    by = 760 + int(math.cos(t * 3.5) * 80)
    flap = int(abs(math.sin(t * 18)) * 18) + 4
    draw.ellipse([bx - flap - 8, by - 14, bx, by + 10], fill=(255, 165, 0), outline=(80, 40, 0), width=2)
