import numpy as np
from PIL import Image, ImageDraw
import imageio
import wave
import subprocess

# ১. ভিডিও সেটিংস: ৩০ সেকেন্ড, 24 FPS, 720x1280
WIDTH, HEIGHT = 720, 1280
FPS = 24
DURATION = 30
TOTAL_FRAMES = FPS * DURATION
VIDEO_NO_AUDIO = "temp_video.mp4"
AUDIO_FILE = "temp_audio.wav"
FINAL_OUTPUT = "cartoon_short_30s.mp4"

# ২. পাইথন দিয়ে ৩০ সেকেন্ডের মিউজিক ও সাউন্ড ইফেক্ট তৈরি (WAV)
SAMPLE_RATE = 44100
t_audio = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)

# হালকা ব্যাকগ্রাউন্ড মেলোডি (চিল কার্টুন বিট)
notes = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]  # C4, E4, G4, C5...
melody = np.zeros_like(t_audio)
beat_dur = 0.5  # প্রতি ০.৫ সেকেন্ডে নোট পরিবর্তন
for i in range(int(DURATION / beat_dur)):
    start = int(i * beat_dur * SAMPLE_RATE)
    end = int((i + 1) * beat_dur * SAMPLE_RATE)
    freq = notes[i % len(notes)]
    segment_t = t_audio[start:end] - (i * beat_dur)
    envelope = np.exp(-3.0 * segment_t)  # স্মুথ ফেড-আউট
    melody[start:end] = 0.25 * envelope * np.sin(2 * np.pi * freq * segment_t)

# লাফানোর সময় "বোয়িং/পপ" সাউন্ড ইফেক্ট যোগ করা
bounce_sound = np.zeros_like(t_audio)
jump_interval = np.pi / 5  # চরিত্রের লাফের সাথে মিল রেখে
for j_time in np.arange(0.3, DURATION, jump_interval):
    s_idx = int(j_time * SAMPLE_RATE)
    e_idx = min(len(t_audio), s_idx + int(0.15 * SAMPLE_RATE))
    seg = np.linspace(0, 0.15, e_idx - s_idx)
    freq_sweep = 300 + 400 * (seg / 0.15)
    bounce_sound[s_idx:e_idx] += 0.2 * np.exp(-15 * seg) * np.sin(2 * np.pi * freq_sweep * seg)

final_audio = np.clip(melody + bounce_sound, -1.0, 1.0)
audio_int16 = (final_audio * 32767).astype(np.int16)

with wave.open(AUDIO_FILE, "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(audio_int16.tobytes())

# ৩. ৩০ সেকেন্ডের ভিডিও ফ্রেম তৈরি
writer = imageio.get_writer(VIDEO_NO_AUDIO, fps=FPS, codec="libx264", quality=8)

for frame in range(TOTAL_FRAMES):
    t = frame / FPS
    
    # আকাশের রঙ সময়ের সাথে ধীরে ধীরে দিন থেকে বিকেল হবে
    sky_r = int(120 + 80 * (t / DURATION))
    sky_g = int(180 - 40 * (t / DURATION))
    sky_b = int(245 - 50 * (t / DURATION))
    img = Image.new("RGB", (WIDTH, HEIGHT), (sky_r, sky_g, sky_b))
    draw = ImageDraw.Draw(img)
    
    # সূর্য ধীরে ধীরে নিচে নামবে
    sun_x = 580 - int(t * 8)
    sun_y = 180 + int(t * 10)
    draw.ellipse([sun_x - 60, sun_y - 60, sun_x + 60, sun_y + 60], fill=(255, 220, 50))
    
    # চলমান মেঘ
    cloud_x = int((frame * 3) % (WIDTH + 200)) - 100
    draw.ellipse([cloud_x, 220, cloud_x + 160, 290], fill=(255, 255, 255))
    draw.ellipse([cloud_x + 40, 190, cloud_x + 130, 270], fill=(255, 255, 255))
    
    # সবুজ মাঠ
    draw.rectangle([0, 950, WIDTH, HEIGHT], fill=(65, 175, 75))
    draw.rectangle([0, 950, WIDTH, 975], fill=(45, 145, 55))
    
    # অ্যানিমেটেড কার্টুন ক্যারেক্টার
    bounce = int(abs(np.sin(t * 5)) * 45)
    cx, cy = WIDTH // 2, 820 - bounce
    
    draw.line([cx - 25, cy + 70, cx - 35, 950], fill=(40, 40, 40), width=12)
    draw.line([cx + 25, cy + 70, cx + 35, 950], fill=(40, 40, 40), width=12)
    draw.rounded_rectangle([cx - 55, cy - 30, cx + 55, cy + 80], radius=25, fill=(235, 75, 75))
    
    wave_y = int(np.sin(t * 10) * 35)
    draw.line([cx - 55, cy, cx - 110, cy + 30], fill=(255, 205, 170), width=12)
    draw.line([cx + 55, cy, cx + 115, cy - 40 + wave_y], fill=(255, 205, 170), width=12)
    
    head_y = cy - 95
    draw.ellipse([cx - 60, head_y - 60, cx + 60, head_y + 60], fill=(255, 205, 170), outline=(40, 40, 40), width=4)
    
    if frame % 60 < 56:
        draw.ellipse([cx - 28, head_y - 18, cx - 12, head_y - 2], fill=(20, 20, 20))
        draw.ellipse([cx + 12, head_y - 18, cx + 28, head_y - 2], fill=(20, 20, 20))
    else:
        draw.line([cx - 28, head_y - 10, cx - 12, head_y - 10], fill=(20, 20, 20), width=4)
        draw.line([cx + 12, head_y - 10, cx + 28, head_y - 10], fill=(20, 20, 20), width=4)
        
    draw.arc([cx - 25, head_y + 5, cx + 25, head_y + 35], start=0, end=180, fill=(20, 20, 20), width=4)
    writer.append_data(np.array(img))

writer.close()

# ৪. FFmpeg দিয়ে ভিডিও এবং অডিও একসাথে জোড়া লাগানো
subprocess.run([
    "ffmpeg", "-y", "-i", VIDEO_NO_AUDIO, "-i", AUDIO_FILE,
    "-c:v", "copy", "-c:a", "aac", "-shortest", FINAL_OUTPUT
], check=True)

print("30-second video with sound generated successfully!")
