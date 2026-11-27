"""Voice only (no music, no sound effects): a gentle compressor, a level match, a peak limiter and a two-pass
loudnorm to -14 LUFS / -1 dBTP, 48 kHz."""
import json
import re
import subprocess

from . import media

COMP = 'acompressor=threshold=0.06:ratio=3:attack=5:release=90:knee=4'


def _measure(src, chain):
    r = subprocess.run([media.FFMPEG, '-hide_banner', '-nostats', '-y', '-i', src, '-vn', '-af',
                        chain + ',loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    txt = r.stderr
    j = txt[txt.rfind('{'):txt.rfind('}') + 1]
    return json.loads(j)


def master(src, out_wav, dur, log=print):
    try:
        m0 = _measure(src, COMP)
        i0 = float(m0['input_i'])
        if i0 < -60:
            log('audio: silent, no voice track')
            return False
        gain = max(-12.0, min(24.0, -15.0 - i0))
        chain = COMP + ',volume=%.2fdB,alimiter=limit=0.708:attack=4:release=60:level=disabled' % gain
        m = _measure(src, chain)
        ln = 'loudnorm=I=-14:TP=-1:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true' % (
            m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset'])
        media.run([media.FFMPEG, '-v', 'error', '-y', '-i', src, '-vn', '-af', chain + ',' + ln + ',aresample=48000,apad',
                   '-t', '%.3f' % dur, '-ac', '2', '-c:a', 'pcm_s16le', out_wav])
        log('audio: voice mastered to -14 LUFS')
        return True
    except Exception as e:
        log('audio: could not master the voice (%s); keeping it as it is' % e)
        try:
            media.run([media.FFMPEG, '-v', 'error', '-y', '-i', src, '-vn', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out_wav])
            return True
        except Exception:
            return False
