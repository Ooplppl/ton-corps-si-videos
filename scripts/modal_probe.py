"""Quels GPU Modal sont utilisables sans moyen de paiement ? (petit test, quelques secondes chacun)"""
import modal, sys
app = modal.App('tcs-probe')
def mk(g):
    @app.function(gpu=g, timeout=120, name=f'p_{g.replace("-", "_")}', serialized=True)
    def f(): import subprocess; return subprocess.run(['nvidia-smi', '-L'], capture_output=True, text=True).stdout
    return f
FS = {g: mk(g) for g in ('T4', 'L4', 'A10G', 'L40S', 'A100-80GB')}
@app.local_entrypoint()
def main():
    for g, f in FS.items():
        try: print('OK', g, f.remote().strip())
        except Exception as e: print('NON', g, str(e)[:160])
