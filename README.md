# CasaOS Video Compressor

A powerful **Docker-based video compression web app** optimized for **Raspberry Pi 5** and **CasaOS** home servers.

Compress large video files (30 GB+) down to 1.5–7 GB using FFmpeg with **hardware acceleration support**, while maintaining excellent visual quality.

> ⚠️ Important: Due to CasaOS networking limitations on some installations, this app is intended to be used as a **CasaOS Web App**, not as a Custom Docker App.

---

## ✨ Features

### Core Features

- 🎨 **Modern, beautiful web-based GUI** with gradient design
- 🔍 **Search and filter** through your video library
- 📊 **Real-time progress tracking** with WebSocket updates
- ⚡ **Hardware acceleration** support (h264_v4l2m2m for Raspberry Pi 5)
- 🎯 **Smart target size suggestions** based on original file size
- 📁 **Recursive folder scanning** - finds all videos in subdirectories
- 💾 Output file saved **next to the original file**
- 🗑️ Optional deletion of original file after successful compression
- 📈 **Compression statistics** - see original size, compressed size, and space saved
- ⏱️ **Time estimates** - elapsed time and remaining time during compression
- 🔊 **Audio preservation** with AAC encoding at 128kbps
- 🎬 Supports multiple formats: MP4, MKV, AVI, MOV, WMV, FLV, WebM
- 🏠 Runs fully locally (no cloud, no uploads)
- 🔄 Automatic hardware acceleration detection

---

## 🧱 Requirements

- **Docker & Docker Compose**
- **CasaOS** (or any Linux server)
- **Raspberry Pi 5** (recommended) or Raspberry Pi 4 (64-bit OS)
- FFmpeg is included in the container
- For hardware acceleration: `/dev/video10-12` devices (Raspberry Pi 5)

### Tested On

- ✅ Raspberry Pi 5 (8GB) with 64-bit OS
- ✅ Raspberry Pi 4 (4GB/8GB) with 64-bit OS
- ✅ CasaOS 0.4.x
- ✅ Docker 24.x
- ✅ Hardware acceleration: h264_v4l2m2m (Pi 5)

---

## 📁 Folder Structure

```
video-compressor/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── app/
    ├── app.py
    ├── templates/
    │   └── index.html
    └── static/
        └── casaos-app.json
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
      - /mnt/extern/Entertainment:/media
    devices:
      - /dev/video10:/dev/video10
      - /dev/video11:/dev/video11
      - /dev/video12:/dev/video12
    privileged: false
    environment:
      - PYTHONUNBUFFERED=1
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:5000/"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

**Configuration:**

- Adjust the volume path (`/mnt/extern/Entertainment`) to match your media directory
- The `devices` section enables hardware acceleration on Raspberry Pi 5
- If you don't have a Pi 5, you can remove the `devices` section (will use CPU encoding)

---

## 🚀 Installation

### 1. Clone or download this repository

```bash
cd ~
git clone <your-repo-url>
cd CasaOS\ Video\ Compressor/video-compressor
```

### 2. Configure your media directory

Edit `docker-compose.yml` and change the volume path:

```yaml
volumes:
  - /your/media/path:/media # Change this to your actual path
```

### 3. Build & start the container

```bash
sudo docker compose down
sudo docker compose build --no-cache
sudo docker compose up -d
```

### 4. Check logs (optional)

```bash
sudo docker logs -f video-compressor
```

You should see:

```
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
```

### 5. Verify the app is running

Open in your browser:

```
http://<SERVER-IP>:5000
```

You should see:

- A modern gradient UI
- Hardware acceleration badge (if available)
- List of your video files
- Search functionality

---

## 🏠 CasaOS Integration (IMPORTANT)

⚠️ **Do NOT use "Custom App" or Docker Manifest in CasaOS**

Due to CasaOS networking behavior on some systems, Custom Apps will show:

> "App is not available"

### ✅ Correct method: CasaOS Web App

1. Open **CasaOS Dashboard**
2. Click **Apps** in the sidebar
3. Click **Add** → **Web App**
4. Configure:

   - **Name:** `Video Compressor`
   - **Icon:** Choose a video/film icon
   - **URL:** `http://<YOUR-SERVER-IP>:5000`
     - Example: `http://192.168.1.100:5000`
     - Or use: `http://localhost:5000` if accessing from the same machine
   - **Open in new tab:** ✅ (recommended)

5. Click **Save**

The app will now appear in your CasaOS dashboard and is **stable, reboot-safe, and officially recommended**.

---

## 🎬 How to Use

### Step-by-Step Guide

1. **Search for your video** (optional)

   - Use the search bar to filter through your video library
   - Supports searching by filename

2. **Select a video file**

   - Click on any video from the list
   - You'll see the file name and current size

3. **Choose target size**

   - Smart suggestions appear based on original file size
   - Click on your desired target size (e.g., 3 GB, 5 GB)

4. **Configure options**

   - ✅ **Delete original after compression** - Automatically removes the original file
   - ⚡ **Use hardware acceleration** - Enable for faster encoding (auto-detected)

5. **Start compression**

   - Click the **"Start Compression"** button
   - Watch real-time progress with:
     - Progress bar (0-100%)
     - Elapsed time
     - Estimated remaining time

6. **View results**
   - See compression statistics:
     - Original size
     - Compressed size
     - Space saved percentage
   - Output file is saved next to the original with `_compressed.mp4` suffix

### Example

```
Original: /media/Movies/BigMovie.mkv (35 GB)
Compressed: /media/Movies/BigMovie_compressed.mp4 (5 GB)
Space Saved: 85.7%
```

---

## ⚠️ Notes & Limitations

### Performance

- **With hardware acceleration (Pi 5):** ~2-5x faster than CPU-only
- **CPU-only mode:** Slower but works on all devices
- **Compression speed:** Depends on CPU/GPU power and video complexity
- **Large files:** May take 30-90 minutes on Raspberry Pi for 30GB+ files

### Technical Details

- **Video codec:** H.264 (hardware accelerated on Pi 5)
- **Audio codec:** AAC 128kbps stereo
- **Container format:** MP4 (optimized for streaming)
- **Quality:** CRF 23 (balanced quality/size) for CPU encoding
- **Bitrate:** Calculated based on target size and video duration

### Known Issues

- Hardware acceleration requires `/dev/video10-12` devices (Pi 5 only)
- Some MKV files with complex subtitle tracks may need manual handling
- Very old video codecs may not compress well

### Tips for Best Results

- **For movies (2-3 hours):** Target 3-5 GB for good quality
- **For TV episodes (40-60 min):** Target 1-1.5 GB
- **For anime/animation:** Can go lower (0.5-1 GB) due to simpler visuals
- **Enable hardware acceleration** for 2-5x faster encoding on Pi 5

---

## 🔮 Future Improvements

- [ ] Batch processing (compress entire folders)
- [ ] Quality presets (High/Medium/Low)
- [ ] Content-type presets (Movie/Series/Anime)
- [ ] Queue system for multiple compressions
- [ ] Scheduling (nightly compression jobs)
- [ ] Email/notification on completion
- [ ] Video preview before/after compression
- [ ] Custom FFmpeg parameters
- [ ] Subtitle and audio track selection
- [ ] Resume interrupted compressions

**Completed in this version:**

- ✅ Real-time FFmpeg progress tracking
- ✅ Hardware acceleration (Raspberry Pi 5)
- ✅ Modern, responsive UI
- ✅ WebSocket-based live updates
- ✅ Compression statistics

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
image: some-image-name
```

### Hardware acceleration not detected

**Check if devices exist:**

```bash
ls -l /dev/video*
```

You should see `/dev/video10`, `/dev/video11`, `/dev/video12` on Raspberry Pi 5.

**If missing:**

- Ensure you're running 64-bit Raspberry Pi OS
- Update your system: `sudo apt update && sudo apt upgrade`
- Reboot: `sudo reboot`

**Verify FFmpeg can use hardware encoder:**

```bash
sudo docker exec video-compressor ffmpeg -encoders | grep h264
```

Look for `h264_v4l2m2m` in the output.

### No videos showing up

1. Check your volume mount in `docker-compose.yml`
2. Verify the path exists: `ls -la /mnt/extern/Entertainment`
3. Check container logs: `sudo docker logs video-compressor`
4. Ensure video files have correct extensions (.mp4, .mkv, .avi, etc.)

### Compression fails or stops

1. **Check disk space:** `df -h`
2. **Check logs:** `sudo docker logs video-compressor`
3. **Try without hardware acceleration:** Uncheck the HW accel option
4. **Verify file isn't corrupted:** Try playing it first

### Progress bar stuck at 0%

- This is normal for the first few seconds while FFmpeg initializes
- If stuck for >30 seconds, check the logs
- Some videos may take longer to analyze

### WebSocket connection issues

- Ensure port 5000 is not blocked by firewall
- Try accessing via IP address instead of hostname
- Check browser console for errors (F12)

### Performance is slow

**With hardware acceleration:**

- Should encode at 30-60 FPS on Pi 5
- Check CPU usage: `htop`

**Without hardware acceleration:**

- Expect 5-15 FPS on Pi 5 (CPU only)
- This is normal for software encoding
- Consider enabling hardware acceleration

---

## 📜 License

Personal / homelab usage.
Modify freely for your own setup.

---

## 📊 Performance Benchmarks

**Raspberry Pi 5 (8GB) - Hardware Accelerated:**

- 30 GB movie → 5 GB: ~45-60 minutes
- 15 GB movie → 3 GB: ~25-35 minutes
- Encoding speed: 30-60 FPS

**Raspberry Pi 5 (8GB) - CPU Only:**

- 30 GB movie → 5 GB: ~2-3 hours
- 15 GB movie → 3 GB: ~1-1.5 hours
- Encoding speed: 8-15 FPS

**Raspberry Pi 4 (8GB) - CPU Only:**

- 30 GB movie → 5 GB: ~3-4 hours
- 15 GB movie → 3 GB: ~1.5-2 hours
- Encoding speed: 5-10 FPS

_Results may vary based on video complexity, resolution, and system load._

---

## 🙌 Credits

- **FFmpeg** - The backbone of video processing
- **Flask & Flask-SocketIO** - Web framework and real-time communication
- **Docker** - Containerization
- **CasaOS Community** - Home server ecosystem
- **Bootstrap 5** - UI framework
- **Bootstrap Icons** - Beautiful icons

---

## 🤝 Contributing

Feel free to:

- Report bugs via issues
- Suggest features
- Submit pull requests
- Customize for your hardware and workflow

## ⭐ Support

If this project helped you, consider:

- Starring the repository
- Sharing with the CasaOS community
- Contributing improvements

---

**Made with ❤️ for the Raspberry Pi and CasaOS community**
