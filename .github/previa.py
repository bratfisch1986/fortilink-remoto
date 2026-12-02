# Prévia: abre o FortiLink Remoto instalado, navega até "Definir senha" e tira prints (saem no registro em base64).
import base64, io, os, subprocess, time
from PIL import ImageGrab
from pywinauto import Desktop
from pywinauto.keyboard import send_keys
from pywinauto import mouse

INST = r"C:\Program Files\FortiLinkRemoto\FortiLinkRemoto.exe"


def foto(nome):
    img = ImageGrab.grab()
    b = io.BytesIO(); img.save(b, "PNG")
    s = base64.b64encode(b.getvalue()).decode()
    print(f"===PRINT {nome} {img.size}")
    for i in range(0, len(s), 8000):
        print("B64:" + s[i:i + 8000])
    print(f"===FIM {nome}")


def janela():
    for w in Desktop(backend="uia").windows():
        if "FortiLink" in (w.window_text() or ""):
            return w
    return None


def listar(w):
    print("---- elementos de", w.window_text())
    for e in w.descendants():
        try:
            t = e.window_text()
            if t:
                print(f"   [{e.element_info.control_type}] {t!r}")
        except Exception:
            pass


def clicar(w, *trechos):
    for e in w.descendants():
        try:
            t = (e.window_text() or "").lower()
        except Exception:
            continue
        if any(x.lower() in t for x in trechos):
            print("clicando em:", repr(e.window_text()))
            e.click_input()
            return True
    print("não achei:", trechos)
    return False


# idioma português do Brasil, como nos computadores do Allan
pasta = os.path.join(os.environ["APPDATA"], "FortiLinkRemoto", "config")
os.makedirs(pasta, exist_ok=True)
with open(os.path.join(pasta, "FortiLinkRemoto_local.toml"), "w", encoding="utf-8") as f:
    f.write("[options]\nlang = 'pt'\n")

subprocess.Popen([INST])
time.sleep(30)
w = janela()
if not w:
    foto("0-sem-janela"); raise SystemExit("janela do programa não abriu")
w.set_focus(); w.maximize(); time.sleep(3)
foto("1-principal")
listar(w)
mouse.click(coords=(164, 297))  # lápis ao lado da senha
time.sleep(5); w = janela(); foto("2-seguranca"); listar(w)
clicar(w, "desbloquear", "unlock")
time.sleep(6); w = janela(); foto("3-desbloqueado"); listar(w)
mouse.scroll(coords=(480, 400), wheel_dist=-6); time.sleep(2); w = janela(); foto("3b-rolado"); listar(w)
clicar(w, "configurar senha permanente", "definir senha permanente", "set permanent password")
time.sleep(4); foto("4-dialogo-vazio")
send_keys("Portaria2024", with_spaces=True); time.sleep(2); foto("5-senha-fraca")
send_keys("^a{BACKSPACE}"); send_keys("Vx7{#}kQ2{!}mR9p"); time.sleep(2); foto("6-senha-forte")
