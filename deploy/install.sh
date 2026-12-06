#!/usr/bin/env bash
# Café Csiga – vezetett telepítő (Pi). Futtatás: bash deploy/install.sh
# Újrafuttatható; minden lépés ellenőriz, és csak azt csinálja meg, ami hiányzik. Enter = az [alapértelmezett] érték.
set -uo pipefail
DIR="$HOME/Documents/csiga-dashboard"
B=$'\e[1m'; G=$'\e[32m'; Y=$'\e[33m'; R=$'\e[31m'; N=$'\e[0m'
step(){ echo; echo "${B}== $* ==${N}"; }
ok(){ echo "  ${G}OK${N} $*"; }
warn(){ echo "  ${Y}FIGYELEM${N} $*"; }
die(){ echo "  ${R}HIBA${N} $*"; exit 1; }
ask(){ local a=""; read -r -p "  $1${2:+ [$2]}: " a || a=""; REPLY_="${a:-${2-}}"; }
yes(){ ask "$1 (i/n)" "${2:-n}"; [[ "$REPLY_" =~ ^[iIyY] ]]; }
envget(){ python3 -c "from generator import upload; print(upload.load_env().get('$1',''))"; }

step "1/9 Hely és környezet"
[ "$(cd "$(dirname "$0")/.." && pwd -P)" = "$(cd "$DIR" 2>/dev/null && pwd -P)" ] || die "A projektnek ide kell kerülnie: $DIR"
cd "$DIR" || die "Nem érem el: $DIR"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || die "Python 3.9 vagy újabb kell (python3 --version)"
command -v systemctl >/dev/null || die "Nincs systemctl – ez a telepítő systemd-s Linuxra (Raspberry Pi OS) készült"
[ -n "${XDG_RUNTIME_DIR:-}" ] || { [ -d "/run/user/$(id -u)" ] && export XDG_RUNTIME_DIR="/run/user/$(id -u)"; }
systemctl --user show-environment >/dev/null 2>&1 || die "A felhasználói systemd nem érhető el (SSH-ból gyakori). Futtasd a Pi asztalán, vagy: export XDG_RUNTIME_DIR=/run/user/\$(id -u)"
ok "projekt: $DIR · $(python3 --version)"

step "2/9 Időzóna"
TZNOW=$(timedatectl show -p Timezone --value 2>/dev/null || cat /etc/timezone 2>/dev/null || echo "?")
if [ "$TZNOW" = "Europe/Budapest" ]; then ok "Europe/Budapest"
else
  warn "az időzóna: $TZNOW (kell: Europe/Budapest, különben a nyitvatartás és a mai nap elcsúszik)"
  if yes "Beállítsam most? (sudo jelszót kérhet)" i; then sudo timedatectl set-timezone Europe/Budapest && ok "beállítva" || warn "nem sikerült, állítsd be kézzel"; fi
fi

step "3/9 SFTP-csomag (paramiko)"
if python3 -c "import paramiko" 2>/dev/null; then ok "megvan"
else
  pip install --user -r requirements.txt 2>/dev/null || pip install --user --break-system-packages -r requirements.txt || die "A paramiko telepítése nem sikerült (sudo apt install -y python3-pip)"
  python3 -c "import paramiko" && ok "telepítve"
fi

step "4/9 Tárhely-beállítások (.env)"
if [ ! -f .env ]; then
  echo "  Nincs .env – most kitöltjük. (A jelszó gépelés közben nem látszik.)"
  ask "Host" "ftp.nethely.hu"; H="$REPLY_"
  ask "Felhasználónév"; U="$REPLY_"
  read -r -s -p "  Jelszó: " P || P=""; echo
  echo "  A 'data' mappa útvonala a tárhelyen, elején '/' nélkül (pl. www/dashboard/data)."
  ask "Útvonal (CSIGA_FTP_DIR)"; D="${REPLY_#/}"
  printf '%s\n' "CSIGA_PROTO=sftp" "CSIGA_FTP_HOST=$H" "CSIGA_FTP_PORT=" "CSIGA_FTP_USER=$U" "CSIGA_FTP_PASS=$P" "CSIGA_FTP_KEY=" "CSIGA_FTP_DIR=$D" > .env
  ok ".env létrehozva"
fi
chmod 600 .env
HOST=$(envget CSIGA_FTP_HOST); USR=$(envget CSIGA_FTP_USER); PW=$(envget CSIGA_FTP_PASS); KEY=$(envget CSIGA_FTP_KEY); FDIR=$(envget CSIGA_FTP_DIR)
[ -n "$HOST" ] && [ -n "$USR" ] || die "A .env-ben üres a CSIGA_FTP_HOST vagy CSIGA_FTP_USER. Szerkeszd (nano .env), majd futtasd újra."
[ -n "$PW" ] || [ -n "$KEY" ] || die "A .env-ben nincs jelszó (CSIGA_FTP_PASS) vagy kulcs (CSIGA_FTP_KEY)."
if [ -z "$FDIR" ]; then warn "A CSIGA_FTP_DIR üres: a fájlok a tárhely GYÖKERÉBE kerülnének."; yes "Biztosan így legyen?" n || die "Töltsd ki a CSIGA_FTP_DIR-t (nano .env), majd futtasd újra."; fi
ok "host: $HOST · felhasználó: $USR · mappa: ${FDIR:-/}"

step "5/9 Kapcsolat kipróbálása a tárhellyel"
if python3 -m generator.upload --test; then :
else
  warn "A kapcsolat nem sikerült (rossz jelszó/mappa, vagy nincs net). Javítsd a .env-et (nano .env)."
  yes "Folytassam a feltöltési teszt nélkül? (a szolgáltatások így is települnek)" n || exit 1
fi

step "6/9 Készlet-riasztás beállításai"
python3 -m generator.stock_settings --show | grep -E "global_reorder_pct" | sed 's/^/  /'
ask "Hány %-os készletnél jelezzen 'rendelni kell'-t? (0–100)" "$(python3 -c 'from generator import stock_settings as s; print(s.load()["global_reorder_pct"])')"
OUT=$(python3 -m generator.stock_settings --global "$REPLY_") && ok "globális küszöb: $REPLY_%" || echo "$OUT"
while yes "Szeretnél egy terméknek egyedi küszöböt? (pl. Beefeater)" n; do
  ask "Terméknév (részlet is jó)"; NM="$REPLY_"; [ -n "$NM" ] || break
  ask "Küszöb %" "10"; OUT=$(python3 -m generator.stock_settings --set "$NM=$REPLY_") && ok "egyedi küszöb elmentve" || echo "  $OUT"
done

step "7/9 Adatbázis és 12 hónapnyi adat"
if [ -f data/csiga.db ] && python3 -c "import sqlite3,sys; sys.exit(0 if sqlite3.connect('data/csiga.db').execute('select count(*) from payments').fetchone()[0] else 1)" 2>/dev/null; then
  ok "már van adat, nem nyúlok hozzá"
else
  echo "  Ez a Pi-n néhány percig is tarthat."
  python3 -m generator.init_db --reset && python3 -m generator.backfill || die "Az adatgenerálás nem sikerült"
fi

step "8/9 Háttérszolgáltatások"
mkdir -p "$HOME/.config/systemd/user"
cp deploy/csiga-live.service deploy/csiga-export.service deploy/csiga-export.timer "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now csiga-live.service csiga-export.timer || die "A szolgáltatások indítása nem sikerült"
loginctl enable-linger "${USER:-$(id -un)}" 2>/dev/null || warn "enable-linger nem sikerült (bejelentkezés nélküli futáshoz kell)"
sleep 2; systemctl --user is-active csiga-live.service | sed 's/^/  csiga-live: /'
ok "az export 5 percenként fut"

step "9/9 Első feltöltés és a dashboard-oldal"
python3 -m generator.export --upload || warn "Az export/feltöltés hibázott – lásd fent; az időzítő 5 percenként újrapróbálja."
PARENT="${FDIR%/*}"; [ "$PARENT" = "$FDIR" ] && PARENT=""
echo "  Az index.html (a dashboard-oldal) a 'data' mappa fölé kerül: /${PARENT}"
if yes "Feltöltsem most az index.html-t?" i; then
  python3 -m generator.upload --index; RC=$?
  if [ $RC -eq 3 ]; then
    warn "Ott már van index.html – felülírás esetén a régi elvész!"
    ask "Felülírjam? (írd be pontosan: IGEN)"; [ "$REPLY_" = "IGEN" ] && python3 -m generator.upload --index --force || echo "  Kihagyva. Töltsd fel kézzel (FileZilla) más mappába, a 'data' mellé."
  fi
fi

echo; echo "${G}${B}Kész.${N} Napló: journalctl --user -u csiga-live -u csiga-export -f"
echo "Nyisd meg böngészőben a weboldalad címét a 'data' mappát tartalmazó mappában (pl. https://cafecsiga.hu/dashboard/)."
