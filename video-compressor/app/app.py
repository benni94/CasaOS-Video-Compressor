from flask import Flask, render_template, request
import os, subprocess

app = Flask(__name__)
MOVIE_DIR = "/movies"

@app.route("/", methods=["GET", "POST"])
def index():
    files = [f for f in os.listdir(MOVIE_DIR) if f.lower().endswith(('.mp4', '.mkv'))]
    if request.method == "POST":
        filename = request.form["file"]
        delete_original = request.form.get("delete") == "on"
        target_size = int(request.form["target"])  # GB

        input_path = os.path.join(MOVIE_DIR, filename)
        output_path = input_path.replace('.', '_compressed.')

        duration = float(subprocess.check_output([
            'ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1', input_path
        ]))

        bitrate = int((target_size * 8 * 1024 * 1024) / duration)

        subprocess.run([
            'ffmpeg','-i', input_path,
            '-b:v', f'{bitrate}', '-preset','slow','-c:a','aac',
            output_path
        ])

        if delete_original:
            os.remove(input_path)

    return render_template("index.html", files=files)

app.run(host="0.0.0.0", port=5000)