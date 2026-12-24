import subprocess, sys
for c in ('pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu', 'pip install -q qwen-tts soundfile', 'sudo apt-get install -y -q sox >/dev/null', 'python3 scripts/audition_qwen.py ' + sys.argv[-1]): print('$', c, flush=True); subprocess.run(c, shell=True)
