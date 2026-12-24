import subprocess, os, traceback, time
O = 'voices/audition'; os.makedirs(O, exist_ok=True)
T = "Et si tu mettais tes écouteurs à fond ? Au fond de ton oreille, il y a un escargot. Enfin, un truc en forme d'escargot."
try:
    import torch, soundfile as sf
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(4); m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign', device_map='cpu', dtype=torch.float32)
    D = {'q1': "Male narrator in his forties, native French speaker without accent. Deep, warm, smooth baritone. Calm, clear, friendly delivery of an animated science documentary, steady flowing pace, subtle dry humour, close studio microphone.",
         'q2': "Homme d'environ 35 ans, français natif, voix grave et douce, posée, très naturelle, légèrement amusée, comme un conteur de vidéos scientifiques animées. Rythme fluide, articulation nette, enregistrement studio.",
         'q3': "Deep resonant low-pitched male voice, French native, serious yet kind documentary storyteller, measured and confident, soft high frequencies, minimal pitch variation.",
         'q4': "Voix masculine grave, un peu jeune, chaleureuse et complice, ton de YouTubeur scientifique calme, sourire dans la voix, français standard."}
    for n, d in D.items():
        t = time.time(); w, sr = m.generate_voice_design(text=T, language='French', instruct=d); sf.write(f'{O}/{n}.wav', w[0], sr); print('ok', n, round(len(w[0]) / sr, 1), 's en', round(time.time() - t), flush=True)
except Exception: traceback.print_exc()
