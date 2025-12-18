# CasaOS Video Compressor

A lightweight **Docker-based video compression web app** designed for **CasaOS** and home servers (e.g. Raspberry Pi).

The app allows you to **reduce very large video files (30 GB+) to ~1.5–7 GB** using FFmpeg, while keeping good visual quality.

> ⚠️ Important: Due to CasaOS networking limitations on some installations, this app is intended to be used as a **CasaOS Web App**, not as a Custom Docker App.

---

## ✨ Features

- Web-based GUI (no CLI usage required)
- Select videos from a mounted folder
- Compress large movies to smaller sizes
- Output file is saved **next to the original file**
- Optional deletion of the original file after successful compression
- Uses FFmpeg (industry standard)
- Runs fully locally (no cloud, no uploads)

---

## 🧱 Requirements

- Docker & Docker Compose
- CasaOS (or any Linux server)
- FFmpeg is included in the container

Tested on:

- Raspberry Pi (64-bit OS)
- CasaOS

---

## 📁 Folder Structure

```
video-compressor/
├── Dockerfile
├── docker-compose.yml
├── app/
│   ├── app.py
│   └── templates/
│       └── index.html
```

---

## 🐳 docker-compose.yml

**Important:** Do NOT set an `image:` field. The image must be built locally.

```yaml
services:
  video-compressor:
    container_name: video-compressor
    build: .
    restart: unless-stopped
    ports:
      - "5000:5000"
    volumes:
      - /DATA/Media/Movies:/movies
```

Adjust the volume path to match your media directory.

---

## 🚀 Installation

### 1. Build & start the container

```bash
cd video-compressor
sudo docker compose down
sudo docker compose build --no-cache
sudo docker compose up -d
```

### 2. Verify the app is running

Open in your browser:

```
http://<SERVER-IP>:5000
```

If the GUI appears, the app is running correctly.

---

## 🏠 CasaOS Integration (IMPORTANT)

⚠️ **Do NOT use "Custom App" or Docker Manifest in CasaOS**

Due to CasaOS networking behavior on some systems, Custom Apps will show:

> "App is not available"

### ✅ Correct method: CasaOS Web App

1. Open CasaOS
2. Go to **Apps → Add → Web App**
3. Configure:

   - **Name:** Video Compressor
   - **URL:**

     ```
     http://<SERVER-IP>:5000
     ```

4. Save

This method is **stable, reboot-safe, and officially recommended**.

---

## 🎬 How It Works

1. Select a video file from the list
2. Choose a target size (or use automatic sizing)
3. Start compression
4. A new compressed file is created next to the original
5. (Optional) Original file is deleted after success

---

## ⚠️ Notes & Limitations

- CPU-only encoding (no GPU acceleration by default)
- Compression speed depends on CPU power
- Large files may take significant time on Raspberry Pi

---

## 🔮 Planned Improvements

- Batch processing (entire folders)
- Presets (Movie / Series / Anime)
- Real FFmpeg progress tracking
- Hardware acceleration (where available)
- Scheduling (nightly compression jobs)

---

## 🛠 Troubleshooting

### App works in browser but not in CasaOS

✔ This is expected if using Custom Apps
✔ Always use **CasaOS Web App** with the direct URL

### Docker tries to pull an image

Ensure your `docker-compose.yml` contains:

```yaml
build: .
```

and **does not contain**:

```yaml
image:
```

---

## 📜 License

Personal / homelab usage.
Modify freely for your own setup.

---

## 🙌 Credits

- FFmpeg
- Docker
- CasaOS Community

---

If you want to extend this project, feel free to customize it for your hardware and workflow.
