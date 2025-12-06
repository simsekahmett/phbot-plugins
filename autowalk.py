# AutoWalk Plugin - phBot
from phBot import *
import QtBind
import time

pName = 'AutoWalk with Chat'
pVersion = '1.3'
pAuthor = '@simsekahmett'
pUrl = 'https://github.com/simsekahmett'

gui = QtBind.init(__name__, pName)

# --- UI ---
lbl = QtBind.createLabel(gui, "AutoWalk Plugin", 20, 10)
lstLog = QtBind.createList(gui, 20, 35, 360, 270)

lblParty = QtBind.createLabel(gui, "Party Üyeleri:", 400, 10)
cmbParty = QtBind.createCombobox(gui, 400, 30, 150, 20)
btnRefresh = QtBind.createButton(gui, "btnRefresh_pressed", "Partiyi Yenile", 560, 30)

btnAdd = QtBind.createButton(gui, "btnAdd_pressed", "Ekle", 400, 60)
lblAuth = QtBind.createLabel(gui, "Yetkili Oyuncular:", 400, 90)
lstAuth = QtBind.createList(gui, 400, 120, 200, 130)
btnRemove = QtBind.createButton(gui, "btnRemove_pressed", "Sil", 400, 270)

authorized_players = []

# --- Yardımcı fonksiyonlar ---
def timestamp():
    return time.strftime("[%H:%M:%S] --- ")

def log(msg):
    QtBind.append(gui, lstLog, msg)

# --- Parti listesi yenile ---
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

# --- Yetkili oyuncu ekle ---
def btnAdd_pressed():
    global authorized_players
    sel = QtBind.text(gui, cmbParty)

    if sel and sel not in authorized_players:
        authorized_players.append(sel)
        QtBind.append(gui, lstAuth, sel)
        log(timestamp() + f"'{sel}' yetkili listesine eklendi.")
    else:
        log(timestamp() + "Seçili oyuncu geçersiz ya da zaten ekli.")

# --- Yetkili oyuncu sil ---
def btnRemove_pressed():
    index = QtBind.currentIndex(gui, lstAuth)

    if index < 0:
        log(timestamp() + "Listeden silmek için bir oyuncu seçin.")
        return

    items = QtBind.getItems(gui, lstAuth)

    if not items or index >= len(items):
        log(timestamp() + "Liste hatası: index geçersiz.")
        return

    player = items[index]

    if player in authorized_players:
        authorized_players.remove(player)

    QtBind.removeAt(gui, lstAuth, index)

    log(timestamp() + f"'{player}' yetkili listeden çıkarıldı.")

# --- Lokasyonlar ---
locations = {
    'dw':     (26265, 3496, 2081, 0),
    'jg':     (25000, 6506, 1006, 0),
    'bandit': (23712, 4845, 143, 0)
}

# --- Chat command handler ---
def handle_chat(t, player, msg):
    global authorized_players

    if msg is None:
        return

    if player not in authorized_players:
        return

    msgLower = msg.lower().strip()

    # WALK komutu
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

            log(timestamp() + f"Gidiliyor → {zoneName} : {x},{y},{z}")
        else:
            log(timestamp() + f"Hata: '{region}' adında bir lokasyon yok.")

    # TEST komutu
    if msgLower.startswith("test "):
        log(timestamp() + f"{player} komutu: {msg}")

# --- Event handler ---
def handle_event(event, data):
    if event in ("joined_party", "left_party", "kicked_party"):
        refresh_party_list()

    if event == "received_text":
        handle_chat(data.get("type"), data.get("name"), data.get("message"))

def event_handle(event, data):
    handle_event(event, data)

# --- Başlangıç ---
refresh_party_list()
log(timestamp() + "Plugin yüklendi: AutoWalk v" + pVersion)
