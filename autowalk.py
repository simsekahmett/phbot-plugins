# AutoWalk Plugin - phBot
# Komut: walk dw  | walk jg | walk bandit

from phBot import *
import QtBind

pName = 'AutoWalk with Chat'
pVersion = '1.0'
pUrl = 'https://github.com/simsekahmett'
pAuthor = '@simsekahmett'

# --- UI ---
gui = QtBind.init(__name__, pName)

lbl = QtBind.createLabel(gui, "AutoWalk Plugin", 20, 10)
lstLog = QtBind.createList(gui, 20, 35, 360, 180)

def log(msg):
    QtBind.append(gui, lstLog, msg)

# --- Hedef Koordinatlar ---
locations = {
    'dw':     (26265, 3496, 2081, 0),
    'jg':     (25000, 6506, 1006, 0),
    'bandit': (23712, 4845, 143, 0)
}

# --- Plugin Yüklendiğinde ---
log("Plugin yüklendi: AutoWalk v" + pVersion)

# --- Chat Listener ---
def handle_chat(t, player, msg):
    if msg is None:
        return

    msgLower = msg.lower().strip()

    if msgLower.startswith("walk "):
        region = msgLower.split(" ", 1)[1].strip()

        if region in locations:
            r, x, y, z = locations[region]
            zoneName = get_zone_name(r)
            
            log(f"Komut alındı: walk {region}")
            log(f"{region} scripti oluşturuluyor")
            script_list = generate_script(r, x, y, z)
            script = '\n'.join(script_list) 
            log(f"Script oluşturuldu")
            log(f"Gidiliyor → {zoneName} : {x},{y},{z}")
            start_script(script)
        else:
            log(f"Hata: '{region}' adında bir lokasyon yok.")

# --- phBot event bağlama ---
def handle_event(event, data):
    if event == "joined_party":
        return
    # Global Chat
    if event == "received_text":
        t = data["type"]
        player = data["name"]
        msg = data["message"]
        handle_chat(t, player, msg)

# Required for phBot
def event_handle(event, data):
    handle_event(event, data)
