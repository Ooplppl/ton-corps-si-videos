import subprocess
for c in ('pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu', 'pip install -q qwen-tts soundfile', 'sudo apt-get install -y -q sox >/dev/null', 'python3 scripts/audition_qwen.py'): print('$', c, flush=True); subprocess.run(c, shell=True)
