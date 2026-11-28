import os
import subprocess
import tempfile
import wave
from PIL import Image, ImageDraw, ImageFont

SCRATCH_DIR = r"C:\Users\Mounika\.gemini\antigravity\brain\19b8858f-4776-498c-b88a-ee3943e127cc\scratch"
OUTPUT_MP4 = os.path.join(os.path.dirname(__file__), "DigiTrust_Demo.mp4")
FFMPEG_EXE = r"C:\KMPlayer\ffmpeg.exe"

SCENES = [
    {
        "id": "01_intro",
        "timestamp": "0:00 - 0:22",
        "title": "1. DigiTrust Overview & The Problem",
        "image": os.path.join(SCRATCH_DIR, "shot_1_dashboard.png"),
        "caption": "Voice-first digital asset transfer for domains, creator channels, repos & licenses — simulated prototype mode.",
        "narration": (
            "Welcome to DigiTrust, a voice-first digital asset ownership verification and transfer application. "
            "In India, transferring domains, creator channels, or code repositories often happens informally over chat "
            "without verifiable proof or regional language access. DigiTrust solves this with six integrated modules and zero paid API keys."
        ),
    },
    {
        "id": "02_language",
        "timestamp": "0:22 - 0:46",
        "title": "2. Dashboard & Multilingual Selection (EN / TE / HI)",
        "image": os.path.join(SCRATCH_DIR, "shot_2_telugu.png"),
        "caption": "Instant localization across English, Telugu, and Hindi with Web Speech API + text fallback.",
        "narration": (
            "On the main Dashboard, users track total assets, verification progress, transfer history, and live alerts. "
            "Switching the Voice Assistant to Telugu or Hindi immediately localizes navigation tabs, KPI cards, "
            "and spoken prompts, while keeping a text input fallback always available."
        ),
    },
    {
        "id": "03_voice_flow",
        "timestamp": "0:46 - 1:18",
        "title": "3. Multi-Turn Voice Workflow Control",
        "image": os.path.join(SCRATCH_DIR, "shot_3_voice_confirm.png"),
        "caption": "\"I want to transfer my domain to Ravi.\" -> \"mounika.in.\" -> \"You want to transfer mounika.in to Ravi. Is that correct?\"",
        "narration": (
            "Voice directly controls the application workflow. When Mounika says, I want to transfer my domain to Ravi, "
            "DigiTrust asks which domain to transfer. After replying mounika dot in, DigiTrust fills both slots, "
            "syncs the Transfer form, and asks for confirmation before creating the request in SQLite."
        ),
    },
    {
        "id": "04_verification",
        "timestamp": "1:18 - 1:42",
        "title": "4. Ownership Verification (Simulated Prototype)",
        "image": os.path.join(SCRATCH_DIR, "shot_4_verification.png"),
        "caption": "Prototype verifier reviews sender simulated ID (SIM-ID-IN-4821) and SHA-256 checksummed proof.",
        "narration": (
            "Confirmed requests enter the Verification Queue. Here, a prototype verifier inspects the sender's "
            "simulated identity ID, the uploaded registrar certificate with its SHA-256 hash, "
            "and transfer conditions before approving verification."
        ),
    },
    {
        "id": "05_consent",
        "timestamp": "1:42 - 2:04",
        "title": "5. Recipient Consent & Ownership Handover",
        "image": os.path.join(SCRATCH_DIR, "shot_5_consent.png"),
        "caption": "Recipient reviews verified transfer terms and explicitly clicks Accept or Reject.",
        "narration": (
            "Switching to the Recipient role lets Ravi inspect the verified transfer terms inside the Consent Inbox "
            "and explicitly accept or reject ownership. Clicking Accept completes the transfer and updates asset ownership."
        ),
    },
    {
        "id": "06_error_recovery",
        "timestamp": "2:04 - 2:24",
        "title": "6. Unclear Speech Error Recovery",
        "image": os.path.join(SCRATCH_DIR, "shot_6_unclear.png"),
        "caption": "Low-confidence or noisy speech triggers a safe warning prompt and clickable recovery chips.",
        "narration": (
            "When the assistant receives noisy or unclear speech, DigiTrust never guesses or triggers an unintended transfer. "
            "Instead, it highlights an amber warning, speaks a helpful retry prompt, and offers quick suggestions and text fallback."
        ),
    },
    {
        "id": "07_tracking_impact",
        "timestamp": "2:24 - 2:48",
        "title": "7. Transaction Tracking, Audit Timeline & Impact",
        "image": os.path.join(SCRATCH_DIR, "shot_7_tracking.png"),
        "caption": "Filterable Pending, Accepted, Rejected & Completed records with timestamped audit trails.",
        "narration": (
            "Finally, Tracking and Records organizes pending, accepted, rejected, and completed transfers with "
            "timestamped audit timelines and SHA-256 record hashes. Built with React, FastAPI, SQLite, and Web Speech API, "
            "DigiTrust deploys with a single Docker Compose command. Thank you for watching."
        ),
    },
]


def synthesize_wav(text: str, wav_path: str) -> float:
    safe_text = text.replace('"', "'")
    ps_script = (
        '$v = New-Object -ComObject SAPI.SpVoice; '
        '$v.Rate = 0; '
        '$s = New-Object -ComObject SAPI.SpFileStream; '
        f'$s.Open("{wav_path}", 3); '
        '$v.AudioOutputStream = $s; '
        f'$v.Speak("{safe_text}") | Out-Null; '
        '$s.Close()'
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], check=True)
    with wave.open(wav_path, "rb") as w:
        frames = w.getnframes()
        rate = w.getframerate()
        return (frames / float(rate)) + 0.7


def _load_font(size: int, bold: bool = False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_frame(scene: dict, out_png: str) -> None:
    width, height = 1920, 1080
    canvas_img = Image.new("RGB", (width, height), "#0F172A")
    draw = ImageDraw.Draw(canvas_img)

    font_title = _load_font(28, bold=True)
    font_badge = _load_font(22, bold=True)
    font_caption = _load_font(24, bold=False)

    # Top bar
    draw.rectangle([0, 0, width, 74], fill="#0F172A")
    draw.rectangle([0, 72, width, 76], fill="#2563EB")

    # Timestamp pill
    draw.rounded_rectangle([36, 16, 210, 58], radius=10, fill="#1D4ED8")
    draw.text((54, 22), scene["timestamp"], font=font_badge, fill="#FFFFFF")

    # Slide title
    draw.text((234, 20), scene["title"], font=font_title, fill="#F8FAFC")
    draw.text((width - 370, 24), "DigiTrust • Live App Demo", font=font_badge, fill="#93C5FD")

    # Stage background
    draw.rectangle([0, 76, width, height - 92], fill="#1E293B")

    # Place centered screenshot (1024x640 -> 1440x900)
    shot = Image.open(scene["image"]).convert("RGB")
    target_w, target_h = 1440, 900
    shot_resized = shot.resize((target_w, target_h), Image.Resampling.LANCZOS)
    x_off = (width - target_w) // 2
    y_off = 82
    draw.rounded_rectangle(
        [x_off - 4, y_off - 4, x_off + target_w + 4, y_off + target_h + 4],
        radius=12,
        fill="#334155",
    )
    canvas_img.paste(shot_resized, (x_off, y_off))

    # Bottom caption bar
    draw.rectangle([0, height - 92, width, height], fill="#0F172A")
    draw.rectangle([0, height - 92, width, height - 90], fill="#10B981")
    draw.text((48, height - 62), scene["caption"], font=font_caption, fill="#E2E8F0")

    canvas_img.save(out_png)


def build_demo_video():
    os.makedirs(os.path.dirname(OUTPUT_MP4), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        segment_files = []
        for scene in SCENES:
            wav_path = os.path.join(tmp, f"{scene['id']}.wav")
            png_path = os.path.join(tmp, f"{scene['id']}.png")
            seg_mp4 = os.path.join(tmp, f"{scene['id']}.mp4")

            duration = synthesize_wav(scene["narration"], wav_path)
            render_frame(scene, png_path)

            cmd = [
                FFMPEG_EXE,
                "-y",
                "-loop", "1",
                "-i", png_path,
                "-i", wav_path,
                "-c:v", "libx264",
                "-t", f"{duration:.2f}",
                "-pix_fmt", "yuv420p",
                "-vf", "scale=1920:1080",
                "-r", "24",
                "-c:a", "libvo_aacenc",
                "-b:a", "128k",
                "-shortest",
                seg_mp4,
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            segment_files.append(seg_mp4)
            print(f"Encoded {scene['id']} ({duration:.1f}s)")

        concat_list = os.path.join(tmp, "concat.txt")
        with open(concat_list, "w", encoding="utf-8") as f:
            for seg in segment_files:
                safe_seg = seg.replace("\\", "/")
                f.write(f"file '{safe_seg}'\n")

        concat_cmd = [
            FFMPEG_EXE,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", concat_list,
            "-c", "copy",
            OUTPUT_MP4,
        ]
        subprocess.run(concat_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        print(f"Generated {OUTPUT_MP4}")


if __name__ == "__main__":
    build_demo_video()
