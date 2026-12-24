"""Voix 3 (q3) : meme timbre, autres tons. arg C = clone du timbre synthetique q3 (empreinte seule, prosodie libre) ; arg D = meme description, tons differents."""
import subprocess, os, sys, traceback, time, glob
O = 'voices/audition2'; os.makedirs(O, exist_ok=True); mode = sys.argv[1]
T = "Et si tu mettais tes écouteurs à fond ? Au fond de ton oreille, il y a un escargot. Enfin, un truc en forme d'escargot. Et tes cellules ? Elles ne repoussent jamais. Les poules, elles, savent les refaire. Pas toi."
def pousse(n):
    subprocess.run('git config user.email a@b; git config user.name voice-bot', shell=True)
    for _ in range(6):
        if subprocess.run(f'git add {O}/{mode}*; git -c user.email=a@b -c user.name=voice-bot commit -qm "ton {n}"; git pull -q --rebase --autostash && git push -q', shell=True).returncode == 0: return
        time.sleep(4)
try:
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4)
    if mode == 'D':
        m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.float32); B = "Deep resonant low-pitched male voice in his late thirties, native French speaker, soft high frequencies. "
        L = [B + "Curious and playful tone: he is telling a friend something amazing, melodic intonation, questions really rise, small smile, natural rhythm with short pauses before the punchlines.",
             B + "Dry, deadpan humour, complicit and relaxed, conversational, slightly ironic on the last words, never solemn, never slow.",
             B + "Lively animated science explainer, warm, enthusiastic and clear, expressive emphasis on key words, brisk flowing pace.",
             B + "Warm fascinated storyteller, gentle wonder, expressive but natural, varied intonation, medium pace, friendly."]
        for i, d in enumerate(L):
            torch.manual_seed(7 + i); t = time.time(); w, sr = m.generate_voice_design(text=T, language='French', instruct=d); sf.write(f'{O}/D{i}.wav', w[0], sr); print('ok D', i, round(len(w[0]) / sr, 1), round(time.time() - t), flush=True); pousse(i)
    else:
        m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-Base', device_map='cpu', dtype=torch.float32)
        for i, (sd, te) in enumerate(((1, .9), (5, 1.0), (11, 1.1))):
            torch.manual_seed(sd); t = time.time(); w, sr = m.generate_voice_clone(text=T, language='French', ref_audio='voices/audition/q3.wav', x_vector_only_mode=True, temperature=te); sf.write(f'{O}/C{i}.wav', w[0], sr); print('ok C', i, round(len(w[0]) / sr, 1), round(time.time() - t), flush=True); pousse(i)
except Exception: traceback.print_exc()
