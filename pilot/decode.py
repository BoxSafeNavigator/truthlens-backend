"""Local trusted-fixture decoding pilot; not a customer upload service."""
import hashlib
import json
import subprocess
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from sampling import select_timestamps


def extract_evidence(source, limit=24):
    """Decode selected frames, returning normalized timestamps and RGB hashes."""
    path = Path(source).resolve(strict=True)
    if not path.is_file() or path.suffix.lower() not in {'.mp4', '.mov'}:
        raise ValueError('expected a local MP4 or MOV file')
    if not 0 < path.stat().st_size <= 32 * 1024 * 1024:
        raise ValueError('fixture size outside pilot bounds')
    if type(limit) is not int or not 2 <= limit <= 240:
        raise ValueError('invalid sample limit')
    probe = subprocess.run(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file', '-f', 'mov', '-select_streams', 'v:0', '-show_frames', '-show_entries', 'frame=best_effort_timestamp_time', '-of', 'json', str(path)], check=True, capture_output=True, timeout=20)
    frames = json.loads(probe.stdout)['frames']
    if not 0 < len(frames) <= 10000:
        raise ValueError('frame count outside pilot bounds')
    pts = [Decimal(f['best_effort_timestamp_time']) for f in frames]
    timestamps = [int(((p-pts[0])*1000).to_integral_value(rounding=ROUND_HALF_UP)) for p in pts]
    selected = select_timestamps(timestamps, limit)
    indices = {t: i for i,t in enumerate(timestamps)}
    filters = '+'.join(f'eq(n\\,{indices[t]})' for t in selected)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-protocol_whitelist', 'file', '-f', 'mov', '-i', str(path), '-map', '0:v:0', '-vf', 'select='+filters+',scale=128:128', '-fps_mode', 'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1'], check=True, capture_output=True, timeout=30).stdout
    size = 128*128*3
    if len(raw) != size*len(selected):
        raise ValueError('decoded frame count mismatch')
    return [{'timestamp_ms':t,'signal':None,'rgb_sha256':hashlib.sha256(raw[i*size:(i+1)*size]).hexdigest()} for i,t in enumerate(selected)]
