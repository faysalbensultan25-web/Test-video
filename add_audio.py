import asyncio
import edge_tts
import numpy as np
import wave
import subprocess

# ১. বাংলা AI ভয়েসওভার তৈরি
async def generate_voice():
    story = (
        "সবুজ গ্রামের রোদেলা উঠানে মিম আর রাফি তাদের ছোট্ট চারাগাছটি দেখে মন খারাপ করল। "
        "গাছটি পানির অভাবে নেতিয়ে পড়েছিল! মিম আর রাফি যত্ন করে পানি দিতেই, "
        "চারাগাছটি আবার সতেজ হয়ে উঠল এবং সুন্দর একটি ফুল ফুটল!"
    )
    communicate = edge_tts.Communicate(story, "bn-BD-NabanitaNeural", rate="-5%")
    await communicate.save("voice.mp3")

asyncio.run(generate_voice())

# ২. হালকা মিষ্টি ব্যাকগ্রাউন্ড মিউজিক তৈরি (২০ সেকেন্ড)
SAMPLE_RATE = 44100
DURATION = 20
t = np.linspace(0, DURATION, int(SAMPLE_RATE * DURATION), endpoint=False)
notes = [392.00, 440.00, 523.25, 587.33, 659.25, 523.25, 440.00, 392.00]
melody = np.zeros_like(t)
beat_dur = 0.5
for i in range(int(DURATION / beat_dur)):
    s = int(i * beat_dur * SAMPLE_RATE)
    e = min(len(t), int((i + 1) * beat_dur * SAMPLE_RATE))
    freq = notes[i % len(notes)]
    seg = t[s:e] - (i * beat_dur)
    melody[s:e] = 0.12 * np.exp(-3.0 * seg) * np.sin(2 * np.pi * freq * seg)

with wave.open("bgm.wav", "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes((melody * 32767).astype(np.int16).tobytes())

# ৩. PNG ফ্রেম + বাংলা ভয়েসওভার + ব্যাকগ্রাউন্ড মিউজিক একসাথে MP4 বানানো
subprocess.run([
    "ffmpeg", "-y",
    "-framerate", "24",
    "-i", "frames/frame_%04d.png",
    "-i", "voice.mp3",
    "-i", "bgm.wav",
    "-filter_complex", "[1:a]volume=1.4[v];[2:a]volume=0.4[m];[v][m]amix=inputs=2:duration=first[a]",
    "-map", "0:v", "-map", "[a]",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
    "mim_rafi_3d_bangla.mp4"
], check=True)

print("Final 3D video with Bangla voiceover and music created!")
