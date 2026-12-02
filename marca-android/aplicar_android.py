#!/usr/bin/env python3
"""Ajustes do FortiLink Remoto só para Android (roda depois de marca/aplicar.py).

Uso: python3 marca-android/aplicar_android.py <pasta do código do RustDesk>
- nome no celular: "FortiLink Remoto"
- identidade fixa do app (nunca muda, para atualizar por cima): br.com.fortilinkseg.remoto
- link fortilinkremoto:// (o botão "Acessar computador" da Central abre o app já conectado)
- ícone da FortiLink
- só para ACESSAR computadores: o celular não pode ser controlado de fora. Sem o serviço de acessibilidade,
  que não é usado nesse caso e faz o Google Play Protect bloquear a instalação fora da loja.
Cada troca é conferida: se o trecho esperado não existir (versão diferente), para com erro.
"""
import glob, os, re, sys
from PIL import Image

PACOTE = "br.com.fortilinkseg.remoto"   # NUNCA trocar depois da primeira entrega
NOME = "FortiLink Remoto"
raiz = sys.argv[1]
aqui = os.path.dirname(os.path.abspath(__file__))


def trocar(arquivo, antigo, novo, vezes=1):
    caminho = os.path.join(raiz, arquivo)
    with open(caminho, encoding="utf-8") as f:
        texto = f.read()
    n = texto.count(antigo)
    if n != vezes:
        sys.exit(f"ERRO: {arquivo}: esperava {vezes}x '{antigo}', achei {n}x. Versão do RustDesk diferente?")
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write(texto.replace(antigo, novo))
    print(f"ok  {arquivo}: '{antigo}' -> '{novo}'")


man = "flutter/android/app/src/main/AndroidManifest.xml"
trocar(man, 'android:label="RustDesk"', f'android:label="{NOME}"')
trocar(man, 'android:label="RustDesk Input"', f'android:label="{NOME} (controle)"')
trocar(man, '<data android:scheme="rustdesk" />', '<data android:scheme="fortilinkremoto" />')

# só acessa: tira o serviço de acessibilidade (controle do próprio celular por outra pessoa)
caminho = os.path.join(raiz, man)
with open(caminho, encoding="utf-8") as f:
    texto = f.read()
novo, n = re.subn(r"\n\s*<service\s+android:name=\"\.InputService\".*?</service>\n", "\n", texto, flags=re.S)
if n != 1 or "BIND_ACCESSIBILITY_SERVICE" in novo or "accessibilityservice" in novo:
    sys.exit(f"ERRO: {man}: não consegui tirar o serviço de acessibilidade ({n}x). Versão do RustDesk diferente?")
with open(caminho, "w", encoding="utf-8", newline="") as f:
    f.write(novo)
print(f"ok  {man}: serviço de acessibilidade retirado")
# e o programa se comporta como "só acessa" (sem a aba de compartilhar a tela do celular)
trocar("libs/hbb_common/src/config.rs", """pub fn is_outgoing_only() -> bool {
    HARD_SETTINGS""", """pub fn is_outgoing_only() -> bool {
    if cfg!(target_os = "android") {
        return true;
    }
    HARD_SETTINGS""")

gr = "flutter/android/app/build.gradle"
trocar(gr, 'applicationId "com.carriez.flutter_hbb"', f'applicationId "{PACOTE}"')
# assinatura: o APK sai assinado só para teste; a assinatura definitiva da FortiLink é aplicada depois
trocar(gr, "signingConfig signingConfigs.release", "signingConfig signingConfigs.debug")

# ícone
icone = Image.open(os.path.join(aqui, "..", "marca", "imagens", "icone-1024.png")).convert("RGBA")
res = os.path.join(raiz, "flutter/android/app/src/main/res")
feitos = 0
for arq in glob.glob(os.path.join(res, "mipmap-*", "*.png")):
    nome = os.path.basename(arq)
    if not nome.startswith("ic_launcher"):
        continue
    w, h = Image.open(arq).size
    if "foreground" in nome:   # ícone adaptável: desenho no centro (área segura ~66%)
        tela = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        m = icone.resize((int(w * 0.66), int(h * 0.66)), Image.LANCZOS)
        tela.alpha_composite(m, ((w - m.width) // 2, (h - m.height) // 2))
        tela.save(arq)
    else:
        icone.resize((w, h), Image.LANCZOS).save(arq)
    feitos += 1
    print(f"ok  ícone {os.path.relpath(arq, raiz)} ({w}x{h})")
if feitos == 0:
    sys.exit("ERRO: nenhum ícone ic_launcher encontrado")
print("Marca Android aplicada.")
