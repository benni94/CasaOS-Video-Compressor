from flask import Flask, render_template, request, redirect, url_for
import os
import subprocess

app = Flask(__name__)

MOVIE_DIR = "/media"
VIDEO_EXTENSIONS = (".mp4", ".mkv", ".avi")

def get_all_movies():
    """Recursively get all movies from MOVIE_DIR"""
    movie_list = []
    for root, dirs, files in os.walk(MOVIE_DIR):
        for f in files:
            if f.lower().endswith(VIDEO_EXTENSIONS):
                movie_list.append(os.path.join(root, f))
    return movie_list

def suggest_target_sizes(file_path):
    """Suggest target sizes based on original file size (GB)"""
    size_gb = os.path.getsize(file_path) / (1024**3)  # Bytes → GB
    suggestions = []

    if size_gb > 30:
        suggestions = [7, 5, 3, 1.5]
    elif size_gb > 15:
        suggestions = [5, 3, 2]
    elif size_gb > 7:
        suggestions = [3, 2, 1.5]
    else:
        suggestions = [1.5, 1]
    return suggestions

@app.route('/')
def index():
    movies = get_all_movies()
    movie_suggestions = {movie: suggest_target_sizes(movie) for movie in movies}
    return render_template('index.html', movies=movies, suggestions=movie_suggestions)

@app.route('/compress', methods=['POST'])
def compress():
    file_path = request.form['file']
    target_size = float(request.form.get('size', 2))  # in GB
    delete_original = 'delete' in request.form

    if file_path and os.path.exists(file_path):
        # Get duration in seconds using ffprobe
        cmd = [
            "ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of",
            "default=noprint_wrappers=1:nokey=1", file_path
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        duration = float(result.stdout)

        # Calculate approximate bitrate
        bitrate_kbps = int((target_size * 8192) / duration)

        dir_name = os.path.dirname(file_path)
        base_name = os.path.basename(file_path)
        name, ext = os.path.splitext(base_name)
        output_file = os.path.join(dir_name, f"{name}_compressed{ext}")

        ffmpeg_cmd = [
            "ffmpeg", "-i", file_path,
            "-b:v", f"{bitrate_kbps}k",
            output_file
        ]

        subprocess.Popen(ffmpeg_cmd)

        if delete_original:
            os.remove(file_path)

    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
