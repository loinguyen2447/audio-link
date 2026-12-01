# Dùng MacBook làm máy phát Audio Link

Audio Link gửi âm thanh hệ thống từ MacBook sang Safari trên iPhone hoặc iPad, hoặc sang trình duyệt trên laptop cùng mạng. Sau lần cài đặt đầu tiên, bạn mở **Audio Link.app**, đợi QR xuất hiện rồi quét bằng Camera.

## Cài đặt một lần

Trên macOS 14 trở lên có [Homebrew](https://brew.sh/), mở Terminal và chạy:

```bash
brew install python@3.12 portaudio ffmpeg
brew install --cask blackhole-2ch
git clone https://github.com/loinguyen2447/audio-link.git
cd audio-link
bash scripts/setup-macos.sh
```

FFmpeg dùng cho chế độ nghe khi khóa màn hình. Khởi động lại Mac sau khi cài trình điều khiển BlackHole. [BlackHole trên Homebrew](https://formulae.brew.sh/cask/blackhole-2ch)

1. Vào **System Settings → Sound → Output** và chọn **BlackHole 2ch**. Nếu muốn nghe trên cả loa Mac, tạo **Multi-Output Device** trong **Audio MIDI Setup**, gồm loa tích hợp và BlackHole. [Hướng dẫn định tuyến của BlackHole](https://github.com/ExistentialAudio/BlackHole/wiki/Getting-Started:-Creating-a-Multi-Output-Device)
2. Trong Finder, mở **Audio Link** ở `~/Applications`. Bạn có thể kéo app vào Dock. Giữ thư mục mã nguồn ở vị trí đã cài, hoặc chạy lại `bash scripts/setup-macos.sh` nếu di chuyển thư mục.
3. Nếu macOS hỏi quyền truy cập đầu vào âm thanh, cấp quyền cho Audio Link hoặc Python để đọc đầu vào ảo BlackHole. Nếu bị từ chối trước đó, kiểm tra **System Settings → Privacy & Security → Microphone**, rồi thoát hẳn và mở lại app.

## Nghe âm thanh

- **Nghe độ trễ thấp:** Quét QR, chọn **Listen → Start listening**. **Auto** ưu tiên PCM stereo và có thể chuyển sang Opus. Thử **Compatible Opus** nếu Wi‑Fi phát giật.
- **Nghe khi khóa màn hình:** Mở bằng Safari, chọn **Listen with screen off**, bấm **Play** rồi đợi tới khi nghe tiếng mới khóa màn hình. Chế độ này có thêm bộ đệm vài giây.
- **Dừng:** Bấm **Stop streaming**. Chọn lại loa MacBook trong **Sound → Output** để phát trực tiếp trên Mac.

Nếu QR hiện nhưng không có tiếng, kiểm tra **Sound → Output**, rồi thử phát nhạc. Nếu bộ phát không khởi động, xem `~/Library/Application Support/Audio Link/server-error.log` hoặc dùng `.venv/bin/python app/server.py --list-devices` trong thư mục Audio Link để kiểm tra BlackHole.
