# AutoWalk Plugin - phBot
from phBot import *
import QtBind
import time

pName = 'AutoWalk with Chat'
pVersion = '1.5'
pAuthor = '@simsekahmett'

gui = QtBind.init(__name__, pName)

# -----------------------------------------
# UI LAYOUT (Yeni Düzen)
# -----------------------------------------

# --- Elle isim ekle ---
lblManual = QtBind.createLabel(gui, "Elle İsim Ekle:", 20, 10)
txtManual = QtBind.createLineEdit(gui, "", 20, 30, 200, 20)
btnManualAdd = QtBind.createButton(gui, "btnManualAdd_pressed", "Manuel Ekle", 230, 29)

# --- Party Üyeleri ---
lblParty = QtBind.createLabel(gui, "Party Üyeleri:", 20, 65)
cmbParty = QtBind.createCombobox(gui, 20, 85, 150, 20)
btnRefresh = QtBind.createButton(gui, "btnRefresh_pressed", "Partiyi Yenile", 180, 85)
btnAdd = QtBind.createButton(gui, "btnAdd_pressed", "Ekle", 280, 85)

# --- Yetkili Oyuncular ---
lblAuth = QtBind.createLabel(gui, "Yetkili Oyuncular:", 20, 120)
lstAuth = QtBind.createList(gui, 20, 140, 280, 150)
btnRemove = QtBind.createButton(gui, "btnRemove_pressed", "Sil", 310, 140)

# --- Log ekranı ---
lstLog = QtBind.createList(gui, 400, 30, 320, 260)

# --- Durdur butonu ---
btnStop = QtBind.createButton(gui, "btnStop_pressed", "DURDUR", 310, 280)
QtBind.setEnabled(gui, btnStop, False)

# -----------------------------------------

authorized_players = []
script_running = False

# -----------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------

def timestamp():
    return time.strftime("[%H:%M:%S] --- ")

def log(msg):
    QtBind.append(gui, lstLog, msg)

# -----------------------------------------
# PARTY LIST FUNCTIONS
# -----------------------------------------

def refresh_party_list():
    QtBind.clear(gui, cmbParty)
    party = get_party()

    if party:
        for pid, info in party.items():
            name = info.get("name")
            if name:
                QtBind.append(gui, cmbParty, name)
        log(timestamp() + "Parti listesi güncellendi.")
    else:
        QtBind.append(gui, cmbParty, "-- Party Yok / Alınamadı --")
        log(timestamp() + "Party bilgisi alınamadı / Parti yok.")

def btnRefresh_pressed():
    refresh_party_list()

# -----------------------------------------
# AUTHORIZED PLAYER ADD/REMOVE
# -----------------------------------------

def btnAdd_pressed():
    sel = QtBind.text(gui, cmbParty)

    if sel and sel not in authorized_players:
        authorized_players.append(sel)
        QtBind.append(gui, lstAuth, sel)
        log(timestamp() + f"'{sel}' yetkili listesine eklendi.")
    else:
        log(timestamp() + "Seçili oyuncu geçersiz ya da zaten ekli.")

def btnManualAdd_pressed():
    name = QtBind.text(gui, txtManual).strip()

    if not name:
        log(timestamp() + "İsim alanı boş.")
        return

    if name in authorized_players:
        log(timestamp() + f"'{name}' zaten listede.")
        return

    authorized_players.append(name)
    QtBind.append(gui, lstAuth, name)

    log(timestamp() + f"'{name}' manuel olarak yetkili listesine eklendi.")
    QtBind.setText(gui, txtManual, "")

def btnRemove_pressed():
    index = QtBind.currentIndex(gui, lstAuth)

    if index < 0:
        log(timestamp() + "Silmek için seçim yap.")
        return

    items = QtBind.getItems(gui, lstAuth)
    player = items[index]

    if player in authorized_players:
        authorized_players.remove(player)

    QtBind.removeAt(gui, lstAuth, index)
    log(timestamp() + f"'{player}' listeden çıkarıldı.")

# -----------------------------------------
# LOCATIONS
# -----------------------------------------

locations = {
    'dw':     (26265, 3496, 2081, 0),
    'jg':     (25000, 6506, 1006, 0),
    'bandit': (23712, 4845, 143, 0)
}

# -----------------------------------------
# STOP SCRIPT
# -----------------------------------------

def btnStop_pressed():
    global script_running

    if script_running:
        stop_script()
        script_running = False
        QtBind.setEnabled(gui, btnStop, False)
        log(timestamp() + "Script durduruldu.")

# -----------------------------------------
# CHAT COMMAND HANDLER
# -----------------------------------------

def handle_chat(t, player, msg):
    global script_running

    if msg is None:
        return

    if player not in authorized_players:
        return

    msgLower = msg.lower().strip()
    
    # STOP WALK komutu
    if msgLower == "stop walk":
        stop_script()
        log(timestamp() + f"{player} komutu: Yürüyüş durduruldu.")
        QtBind.setEnabled(gui, btnStop, False)
        return

    # WALK command
    if msgLower.startswith("walk "):
        region = msgLower.split(" ", 1)[1].strip()

        if region in locations:
            r, x, y, z = locations[region]

            try:
                zoneName = get_zone_name(r)
            except:
                zoneName = f"ZoneID:{r}"

            log(timestamp() + f"{player} komutu: walk {region}")
            log(timestamp() + "Script oluşturuluyor...")

            script = '\n'.join(generate_script(r, x, y, z))
            start_script(script)

            script_running = True
            QtBind.setEnabled(gui, btnStop, True)

            log(timestamp() + f"Gidiliyor → {zoneName} : {x},{y},{z}")

        else:
            log(timestamp() + f"Hata: '{region}' adında lokasyon yok.")

# -----------------------------------------
# EVENT HANDLER
# -----------------------------------------

def handle_event(event, data):
    if event in ("joined_party", "left_party", "kicked_party"):
        refresh_party_list()

    if event == "received_text":
        handle_chat(data.get("type"), data.get("name"), data.get("message"))

def event_handle(event, data):
    handle_event(event, data)

# -----------------------------------------
# INIT
# -----------------------------------------

refresh_party_list()
log(timestamp() + "Plugin yüklendi: AutoWalk v" + pVersion)
