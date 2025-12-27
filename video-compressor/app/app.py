from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import os
import subprocess
import threading
import re
import json
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'video-compressor-secret'
socketio = SocketIO(app, cors_allowed_origins="*")

MOVIE_DIR = "/media"
VIDEO_EXTENSIONS = (".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm")
active_compressions = {}

def get_all_movies():
    """Recursively get all movies from MOVIE_DIR"""
    movie_list = []
    try:
        for root, dirs, files in os.walk(MOVIE_DIR):
            for f in files:
                if f.lower().endswith(VIDEO_EXTENSIONS):
                    full_path = os.path.join(root, f)
                    movie_list.append(full_path)
    except Exception as e:
        print(f"Error scanning directory: {e}")
    return sorted(movie_list)

def get_video_info(file_path):
    """Get video duration and size information"""
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration,size", "-of",
            "json", file_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        info = json.loads(result.stdout)
        duration = float(info['format'].get('duration', 0))
        size = int(info['format'].get('size', 0))
        return duration, size
    except Exception as e:
        print(f"Error getting video info: {e}")
        return 0, 0

def suggest_target_sizes(file_path):
    """Suggest target sizes based on original file size (GB)"""
    try:
        size_gb = os.path.getsize(file_path) / (1024**3)
        suggestions = []

        if size_gb > 30:
            suggestions = [7, 5, 3, 1.5]
        elif size_gb > 15:
            suggestions = [5, 3, 2]
        elif size_gb > 7:
            suggestions = [3, 2, 1.5]
        elif size_gb > 2:
            suggestions = [1.5, 1, 0.5]
        else:
            suggestions = [1, 0.5]
        return suggestions
    except:
        return [2, 1.5, 1]

def check_hardware_acceleration():
    """Check if hardware acceleration is available on Raspberry Pi 5"""
    try:
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-encoders"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        output = result.stdout
        if "h264_v4l2m2m" in output:
            return "h264_v4l2m2m"
        elif "h264_omx" in output:
            return "h264_omx"
    except:
        pass
    return None

def compress_video(file_path, target_size, delete_original, use_hw_accel, job_id):
    """Background thread to compress video with progress tracking"""
    try:
        duration, original_size = get_video_info(file_path)
        
        if duration == 0:
            socketio.emit('compression_error', {
                'job_id': job_id,
                'error': 'Could not read video duration'
            })
            return

        bitrate_kbps = int((target_size * 8192) / duration)
        
        dir_name = os.path.dirname(file_path)
        base_name = os.path.basename(file_path)
        name, ext = os.path.splitext(base_name)
        output_file = os.path.join(dir_name, f"{name}_compressed.mp4")

        hw_encoder = check_hardware_acceleration() if use_hw_accel else None
        
        ffmpeg_cmd = ["ffmpeg", "-y", "-i", file_path]
        
        if hw_encoder == "h264_v4l2m2m":
            ffmpeg_cmd.extend([
                "-c:v", "h264_v4l2m2m",
                "-b:v", f"{bitrate_kbps}k",
                "-maxrate", f"{int(bitrate_kbps * 1.2)}k",
                "-bufsize", f"{int(bitrate_kbps * 2)}k"
            ])
        elif hw_encoder == "h264_omx":
            ffmpeg_cmd.extend([
                "-c:v", "h264_omx",
                "-b:v", f"{bitrate_kbps}k"
            ])
        else:
            ffmpeg_cmd.extend([
                "-c:v", "libx264",
                "-preset", "medium",
                "-crf", "23",
                "-b:v", f"{bitrate_kbps}k",
                "-maxrate", f"{int(bitrate_kbps * 1.2)}k",
                "-bufsize", f"{int(bitrate_kbps * 2)}k"
            ])
        
        ffmpeg_cmd.extend([
            "-c:a", "aac",
            "-b:a", "128k",
            "-ac", "2",
            "-movflags", "+faststart",
            "-progress", "pipe:1",
            output_file
        ])

        active_compressions[job_id] = {'status': 'running', 'progress': 0}
        
        process = subprocess.Popen(
            ffmpeg_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            bufsize=1
        )

        for line in process.stdout:
            if 'out_time_ms' in line:
                try:
                    time_ms = int(line.split('=')[1].strip())
                    time_s = time_ms / 1000000
                    progress = min(int((time_s / duration) * 100), 99)
                    
                    active_compressions[job_id]['progress'] = progress
                    socketio.emit('compression_progress', {
                        'job_id': job_id,
                        'progress': progress,
                        'time': time_s,
                        'duration': duration
                    })
                except:
                    pass

        process.wait()
        
        if process.returncode == 0:
            if os.path.exists(output_file):
                compressed_size = os.path.getsize(output_file)
                compression_ratio = (1 - compressed_size / original_size) * 100
                
                active_compressions[job_id] = {'status': 'completed', 'progress': 100}
                socketio.emit('compression_complete', {
                    'job_id': job_id,
                    'output_file': output_file,
                    'original_size': original_size / (1024**3),
                    'compressed_size': compressed_size / (1024**3),
                    'compression_ratio': compression_ratio
                })
                
                if delete_original:
                    time.sleep(1)
                    os.remove(file_path)
            else:
                raise Exception("Output file not created")
        else:
            stderr = process.stderr.read()
            raise Exception(f"FFmpeg failed: {stderr[:200]}")
            
    except Exception as e:
        active_compressions[job_id] = {'status': 'error', 'progress': 0}
        socketio.emit('compression_error', {
            'job_id': job_id,
            'error': str(e)
        })

@app.route('/')
def index():
    movies = get_all_movies()
    movie_data = []
    for movie in movies:
        try:
            size_gb = os.path.getsize(movie) / (1024**3)
            movie_data.append({
                'path': movie,
                'name': os.path.basename(movie),
                'size': round(size_gb, 2),
                'suggestions': suggest_target_sizes(movie)
            })
        except:
            pass
    
    hw_accel = check_hardware_acceleration()
    return render_template('index.html', movies=movie_data, hw_accel=hw_accel)

@app.route('/compress', methods=['POST'])
def compress():
    try:
        data = request.get_json()
        file_path = data.get('file')
        target_size = float(data.get('size', 2))
        delete_original = data.get('delete', False)
        use_hw_accel = data.get('hw_accel', True)
        
        if not file_path or not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 400
        
        job_id = f"job_{int(time.time() * 1000)}"
        
        thread = threading.Thread(
            target=compress_video,
            args=(file_path, target_size, delete_original, use_hw_accel, job_id)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({'job_id': job_id, 'status': 'started'})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/status/<job_id>')
def get_status(job_id):
    status = active_compressions.get(job_id, {'status': 'unknown', 'progress': 0})
    return jsonify(status)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)
