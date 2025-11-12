import os, pathlib

def beep():
    """Play a beep sound if simpleaudio is available"""
    try:
        import simpleaudio as sa
        wav = os.getenv('ALERT_WAV', 'beep.wav')
        if pathlib.Path(wav).exists():
            sa.WaveObject.from_wave_file(wav).play()
    except ImportError:
        print('[!] simpleaudio not available - skipping audio notification')
    except Exception as e:
        print(f'[!] Audio notification failed: {e}')
