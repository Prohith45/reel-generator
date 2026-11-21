#!/usr/bin/env python3
"""
scripts/generate_tech_bed.py
Synthesizes a subtle, clean, copyright-free 60-second lo-fi / tech ambient bed
at assets/music/style_a_tech_bed.wav.
Musical specs:
- 128 BPM
- Soft sub-bass pulse
- Warm low-pass filtered D-minor / F-major ambient synth pad
- Zero harsh highs (low-pass filtered at 900 Hz)
- 44100 Hz Stereo WAV
"""

import os
from pathlib import Path
import numpy as np
import scipy.signal as signal
import soundfile as sf

def generate_ambient_pad(sr=44100, duration=60.0, bpm=128):
    total_samples = int(sr * duration)
    t = np.linspace(0, duration, total_samples, endpoint=False)
    
    # 1. Chord Progression (Dm9 -> Bbmaj7 -> Fmaj7 -> C)
    # Chord cycle length = 8 bars at 128 BPM = 32 beats = 15.0 seconds per cycle (4 cycles in 60s)
    beat_dur = 60.0 / bpm
    bar_dur = beat_dur * 4 # 1.875s
    chord_dur = bar_dur * 2 # 3.75s per chord
    
    chords = [
        # Dm9: D3 (146.83), F3 (174.61), A3 (220.00), C4 (261.63), E4 (329.63)
        [146.83, 174.61, 220.00, 261.63, 329.63],
        # Bbmaj7: Bb2 (116.54), D3 (146.83), F3 (174.61), A3 (220.00)
        [116.54, 146.83, 174.61, 220.00],
        # Fmaj7: F2 (87.31), A2 (110.00), C3 (130.81), E3 (164.81), A3 (220.00)
        [87.31, 110.00, 130.81, 164.81, 220.00],
        # Csus2 / C: C3 (130.81), G3 (196.00), D4 (293.66), E4 (329.63)
        [130.81, 196.00, 293.66, 329.63]
    ]
    
    pad_left = np.zeros(total_samples, dtype=np.float32)
    pad_right = np.zeros(total_samples, dtype=np.float32)
    
    # Render evolving pads
    for chord_idx, chord_freqs in enumerate(chords):
        # Starts at chord_idx * chord_dur, repeats every 15.0s
        for cycle in range(int(np.ceil(duration / (len(chords) * chord_dur)))):
            start_t = cycle * (len(chords) * chord_dur) + chord_idx * chord_dur
            if start_t >= duration:
                continue
            end_t = min(duration, start_t + chord_dur + 1.0) # 1s crossfade overlap
            
            s_idx = int(start_t * sr)
            e_idx = int(end_t * sr)
            chord_len = e_idx - s_idx
            if chord_len <= 0:
                continue
                
            local_t = np.linspace(0, end_t - start_t, chord_len, endpoint=False)
            
            # Smooth attack and release envelope
            fade_in = np.sin(np.linspace(0, np.pi / 2, int(min(chord_len // 3, sr * 1.2)))) ** 2
            fade_out = np.cos(np.linspace(0, np.pi / 2, int(min(chord_len // 3, sr * 1.5)))) ** 2
            env = np.ones(chord_len, dtype=np.float32)
            env[:len(fade_in)] = fade_in
            env[-len(fade_out):] = fade_out
            
            # Sum slightly detuned sines + soft harmonics for warmth
            chord_sig_l = np.zeros(chord_len, dtype=np.float32)
            chord_sig_r = np.zeros(chord_len, dtype=np.float32)
            
            for f in chord_freqs:
                # Detuned stereo oscillators
                chord_sig_l += 0.25 * np.sin(2 * np.pi * (f - 0.4) * local_t)
                chord_sig_r += 0.25 * np.sin(2 * np.pi * (f + 0.4) * local_t)
                # Subtle second harmonic (warmth)
                chord_sig_l += 0.08 * np.sin(2 * np.pi * (f * 2) * local_t)
                chord_sig_r += 0.08 * np.sin(2 * np.pi * (f * 2) * local_t)
                
            pad_left[s_idx:e_idx] += chord_sig_l * env
            pad_right[s_idx:e_idx] += chord_sig_r * env
            
    # 2. Warm Butterworth Low-Pass Filter on Pad (removes all harsh highs above 850 Hz)
    b_pad, a_pad = signal.butter(4, 850 / (sr / 2), btype='low')
    pad_left = signal.lfilter(b_pad, a_pad, pad_left)
    pad_right = signal.lfilter(b_pad, a_pad, pad_right)
    
    # 3. Soft Sub-Bass Pulse on every half note (every 2 beats = 0.9375s)
    bass_track = np.zeros(total_samples, dtype=np.float32)
    sub_pulse_interval = beat_dur * 2 # 0.9375s
    sub_notes = [73.42, 58.27, 43.65, 65.41] # Root notes D2, Bb1, F1, C2
    
    for beat_idx in range(int(duration / sub_pulse_interval)):
        pulse_start = beat_idx * sub_pulse_interval
        pulse_len_s = 0.75 # Soft decayed tone
        s_idx = int(pulse_start * sr)
        e_idx = min(total_samples, int((pulse_start + pulse_len_s) * sr))
        p_len = e_idx - s_idx
        if p_len <= 0:
            continue
            
        p_t = np.linspace(0, (e_idx - s_idx) / sr, p_len, endpoint=False)
        # Smooth exponential decay envelope
        p_env = np.exp(-3.5 * p_t) * np.sin(np.linspace(0, np.pi, p_len))
        
        # Select root note corresponding to the current active chord
        chord_num = int((pulse_start % 15.0) // chord_dur) % len(sub_notes)
        freq = sub_notes[chord_num]
        
        # Deep pure sine wave sub
        pulse_wave = np.sin(2 * np.pi * freq * p_t)
        bass_track[s_idx:e_idx] += 0.35 * pulse_wave * p_env

    # Low-pass filter the bass at 180 Hz
    b_bass, a_bass = signal.butter(3, 180 / (sr / 2), btype='low')
    bass_track = signal.lfilter(b_bass, a_bass, bass_track)
    
    # 4. Subtle Lo-Fi Rhythm Texture / Shaker clicks (filtered pink-noise ticks)
    click_track = np.zeros(total_samples, dtype=np.float32)
    for k in range(int(duration / beat_dur)):
        c_start = int(k * beat_dur * sr)
        c_len = int(0.025 * sr) # 25ms tick
        if c_start + c_len < total_samples:
            noise = np.random.uniform(-1, 1, c_len).astype(np.float32)
            c_env = np.exp(-np.linspace(0, 10, c_len))
            click_track[c_start:c_start + c_len] += noise * c_env * 0.04
            
    # Bandpass clicks between 800 Hz and 2500 Hz
    b_click, a_click = signal.butter(2, [800 / (sr / 2), 2500 / (sr / 2)], btype='band')
    click_track = signal.lfilter(b_click, a_click, click_track)
    
    # 5. Composite Mix
    mix_left = pad_left * 0.65 + bass_track * 0.55 + click_track * 0.40
    mix_right = pad_right * 0.65 + bass_track * 0.55 + click_track * 0.40
    
    # 6. Global volume normalization (-16 LUFS / -14 dBFS RMS equivalent)
    rms = np.sqrt(np.mean(mix_left**2 + mix_right**2) / 2.0)
    target_rms = 0.08 # Soft ambient bed
    if rms > 0:
        gain = target_rms / rms
        mix_left *= gain
        mix_right *= gain
        
    # Peak clamp
    peak = max(np.max(np.abs(mix_left)), np.max(np.abs(mix_right)))
    if peak > 0.85:
        mix_left = mix_left * (0.85 / peak)
        mix_right = mix_right * (0.85 / peak)
        
    stereo_audio = np.stack([mix_left, mix_right], axis=1)
    return stereo_audio, sr


def main():
    repo_root = Path(__file__).resolve().parent.parent
    music_dir = repo_root / "assets" / "music"
    music_dir.mkdir(parents=True, exist_ok=True)
    out_file = music_dir / "style_a_tech_bed.wav"
    
    print(f"Synthesizing 60-second tech ambient bed...")
    audio, sr = generate_ambient_pad(sr=44100, duration=60.0, bpm=128)
    sf.write(str(out_file), audio, sr, subtype='PCM_16')
    print(f"[SUCCESS] Ambient bed written to: {out_file} ({out_file.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
