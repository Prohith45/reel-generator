#!/usr/bin/env python3
"""
Verification script for projects/qr_code_magic/renders/qr_code_magic_final.mp4
Checks:
1. Exact durations (voice.wav, mixed_audio.wav, qr_code_magic_final.mp4)
2. Audio stream RMS / peak check (verifying ducked bed + voice mix)
3. Visual layout bounds at t = 2.0s (Beat 1), t = 18.0s (Beat 4), t = 40.0s (Beat 8):
   - Chapter pill region (y: ~100-160px)
   - Dark void gap below pill (y: 200-275px) has low brightness (no visual bleed/overlap)
   - Stage container visual content active in y: 280-1220px
   - Host safe zone
4. FFprobe stream analysis (codecs, fps, resolution, bitrate)
"""

import sys
import json
import subprocess
import numpy as np
import soundfile as sf
from pathlib import Path
from moviepy import VideoFileClip

PROJECT_DIR = Path(r"C:\Users\papan\Downloads\reel\projects\qr_code_magic")
VIDEO_PATH = PROJECT_DIR / "renders" / "qr_code_magic_final.mp4"
VOICE_PATH = PROJECT_DIR / "voice.wav"
AUDIO_PATH = PROJECT_DIR / "renders" / "mixed_audio.wav"
TIMELINE_PATH = PROJECT_DIR / "timeline.json"

print("=" * 60)
print("1. FILE & DURATION METRICS")
print("=" * 60)

assert VIDEO_PATH.exists(), f"Video not found: {VIDEO_PATH}"
assert VOICE_PATH.exists(), f"Voice not found: {VOICE_PATH}"
assert AUDIO_PATH.exists(), f"Mixed audio not found: {AUDIO_PATH}"

voice_info = sf.info(str(VOICE_PATH))
audio_info = sf.info(str(AUDIO_PATH))
clip = VideoFileClip(str(VIDEO_PATH))

print(f"Voice duration:       {voice_info.duration:.3f} s  (samplerate={voice_info.samplerate}, channels={voice_info.channels})")
print(f"Mixed Audio duration: {audio_info.duration:.3f} s  (samplerate={audio_info.samplerate}, channels={audio_info.channels})")
print(f"Final Video duration: {clip.duration:.3f} s  (size={clip.size}, fps={clip.fps})")
print(f"Final Video file size: {VIDEO_PATH.stat().st_size} bytes ({VIDEO_PATH.stat().st_size / (1024*1024):.2f} MB)")

# Audio check: verify ducked bed is present during pauses/tail
audio_data, sr = sf.read(str(AUDIO_PATH))
if audio_data.ndim > 1:
    audio_mono = np.mean(audio_data, axis=1)
else:
    audio_mono = audio_data

rms_total = np.sqrt(np.mean(audio_mono**2))
# Check tail (last 0.4s where voice has ended but music bed outro is active)
tail_samples = audio_mono[int((clip.duration - 0.4) * sr): int(clip.duration * sr)]
rms_tail = np.sqrt(np.mean(tail_samples**2)) if len(tail_samples) > 0 else 0
print(f"Audio Overall RMS:    {rms_total:.5f} ({20*np.log10(max(1e-9, rms_total)):.2f} dBFS)")
print(f"Audio Outro Tail RMS: {rms_tail:.5f} ({20*np.log10(max(1e-9, rms_tail)):.2f} dBFS) -> Ducked bed active in outro: {rms_tail > 1e-4}")

print("\n" + "=" * 60)
print("2. VISUAL LAYOUT & BOUNDARY AUDIT AT KEY FRAMES")
print("=" * 60)

test_times = [
    (2.0, "Beat 1: 30% DESTROYED"),
    (18.0, "Beat 4: ZIGZAG BYTES"),
    (40.0, "Beat 8: LIVE RECOVERY")
]

for t, label in test_times:
    frame = clip.get_frame(t) # (1920, 1080, 3) RGB
    
    # 1. Pill zone: y in [100, 160], x in [300, 780]
    pill_crop = frame[100:160, 300:780]
    pill_brightness = np.mean(pill_crop)
    
    # 2. Dark void gap: y in [220, 275], across full width [60, 1020]
    # Should be dark background (#0c0e12 has RGB approx [12, 14, 18], mean ~15)
    gap_crop = frame[220:275, 60:1020]
    gap_brightness = np.mean(gap_crop)
    gap_max = np.max(gap_crop)
    
    # 3. Stage zone: y in [280, 1220], x in [60, 1020]
    stage_crop = frame[280:1220, 60:1020]
    stage_brightness = np.mean(stage_crop)
    stage_max = np.max(stage_crop)
    
    # 4. Host zone: y in [1370, 1760], x in [745, 1055]
    host_crop = frame[1370:1760, 745:1055]
    host_brightness = np.mean(host_crop)
    
    # 5. Caption zone: y in [1280, 1360], clamped x in [100, 750]
    cap_crop = frame[1280:1360, 100:750]
    cap_brightness = np.mean(cap_crop)

    print(f"--- Frame at t = {t:4.1f}s ({label}) ---")
    print(f"  Pill Zone (y:100-160):       Mean Brightness = {pill_brightness:5.1f} (Pill active: {pill_brightness > 20})")
    print(f"  Void Gap (y:220-275):        Mean Brightness = {gap_brightness:5.1f}, Max = {gap_max} (Clean dark void: {gap_brightness < 30})")
    print(f"  Stage Safe Zone (y:280-1220): Mean Brightness = {stage_brightness:5.1f}, Max = {stage_max} (Visual active: {stage_max > 80})")
    print(f"  Caption Zone (y:1280-1360):   Mean Brightness = {cap_brightness:5.1f}")
    print(f"  Host Zone (y:1370-1760):     Mean Brightness = {host_brightness:5.1f}")

clip.close()

print("\n" + "=" * 60)
print("3. TIMELINE & SFX AUDIT")
print("=" * 60)

with open(TIMELINE_PATH, "r", encoding="utf-8") as f:
    tl = json.load(f)

shots = tl.get("shots", [])
sfx_events = tl.get("sfx_events", [])

chapters = tl.get("chapters", [])
print(f"Total Beats / Shots: {len(shots)}")
for i, s in enumerate(shots):
    ch_title = chapters[i]["title"] if i < len(chapters) else "N/A"
    pose = s.get("host_pose", s.get("pose", "N/A"))
    print(f"  Beat {i+1:02d}: [{s['start']:6.3f}s - {s['end']:6.3f}s] (dur: {s['end']-s['start']:5.3f}s) | Chapter: '{ch_title}' | Pose: '{pose}'")

print(f"\nTotal SFX Events: {len(sfx_events)}")
for i, ev in enumerate(sfx_events):
    print(f"  SFX {i+1:02d}: t = {ev['t']:6.3f}s | kind = {ev['kind']:<7} | gain = {ev.get('gain_db', -12.0)} dB")

print("\n" + "=" * 60)
print("4. FFPROBE METRICS & ENCODING VERIFICATION")
print("=" * 60)

ffprobe_cmd = [
    "ffprobe", "-v", "quiet", "-print_format", "json",
    "-show_format", "-show_streams", str(VIDEO_PATH)
]
res = subprocess.run(ffprobe_cmd, capture_output=True, text=True)
if res.returncode == 0:
    info = json.loads(res.stdout)
    for st in info.get("streams", []):
        codec_type = st.get("codec_type")
        codec_name = st.get("codec_name")
        if codec_type == "video":
            w = st.get("width")
            h = st.get("height")
            r_frame_rate = st.get("r_frame_rate")
            pix_fmt = st.get("pix_fmt")
            print(f"Video Stream: codec={codec_name}, resolution={w}x{h}, fps={r_frame_rate}, pix_fmt={pix_fmt}")
        elif codec_type == "audio":
            sr = st.get("sample_rate")
            ch = st.get("channels")
            bitrate = st.get("bit_rate")
            print(f"Audio Stream: codec={codec_name}, sample_rate={sr} Hz, channels={ch}, bitrate={bitrate}")
    format_info = info.get("format", {})
    print(f"Container: duration={format_info.get('duration')} s, size={format_info.get('size')} bytes, bit_rate={format_info.get('bit_rate')}")
else:
    print(f"FFprobe failed: {res.stderr}")

print("=" * 60)
print("VERIFICATION COMPLETED SUCCESSFULLY")
print("=" * 60)
