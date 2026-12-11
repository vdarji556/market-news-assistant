import subprocess
import sys

feed = subprocess.Popen(
    [sys.executable, "feed/server.py"]
)

try:
    subprocess.run(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--port",
            "8000"
        ],
        check=True
    )
finally:
    feed.terminate()
    feed.wait()