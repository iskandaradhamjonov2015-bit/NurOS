#!/usr/bin/env bash
# NurOS ISO yig'uvchi skript.
# Debian 13 (trixie) da root sifatida ishga tushiring:  sudo ./build.sh
# Natija: out/<nom>-<versiya>-amd64.iso
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck source=os.conf
. ./os.conf

if [ "$(id -u)" -ne 0 ]; then
  echo "Xato: root huquqi kerak. Shunday ishga tushiring:  sudo ./build.sh" >&2
  exit 1
fi
if ! grep -qi '^ID=debian' /etc/os-release; then
  echo "Ogohlantirish: bu skript Debian 13 da sinovdan o'tkazilgan. Boshqa tizimda xato chiqishi mumkin." >&2
fi

echo "==> 1/5  Kerakli dasturlar o'rnatilmoqda"
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  live-build debootstrap xorriso squashfs-tools mtools dosfstools \
  grub-efi-amd64-bin grub-pc-bin syslinux syslinux-common isolinux \
  git ca-certificates sassc libglib2.0-dev-bin libxml2-utils rsync \
  python3 python3-cairo fonts-dejavu-core gtk-update-icon-cache sudo ncurses-bin

echo "==> Logotip va fon rasmlari chizilmoqda"
python3 "$ROOT/tools/make_assets.py" "$ROOT/assets" "$OS_NAME" "$OS_VERSION"

WORK="$ROOT/work"
OUT="$ROOT/out"
if [ -d "$WORK" ]; then (cd "$WORK" && lb clean --purge >/dev/null 2>&1) || true; fi
rm -rf "$WORK"
mkdir -p "$WORK" "$OUT"
cd "$WORK"

echo "==> 2/5  live-build sozlanmoqda"
VOLUME="$(echo "${OS_NAME}_${OS_VERSION}" | tr '[:lower:]' '[:upper:]' | tr -c 'A-Z0-9_\n' '_' | cut -c1-32)"
lb config \
  --distribution "$DEBIAN_RELEASE" \
  --archive-areas "main contrib non-free non-free-firmware" \
  --debian-installer none \
  --binary-images iso-hybrid \
  --iso-application "$OS_NAME" \
  --iso-volume "$VOLUME" \
  --iso-publisher "$OS_PUBLISHER" \
  --image-name "$OS_ID" \
  --memtest none \
  --bootappend-live "boot=live components quiet splash hostname=${OS_ID} username=${LIVE_USER} locales=${LOCALE} keyboard-layouts=${KEYBOARDS} timezone=${TIMEZONE}"

# Yuklanish menyusi (ISO'dan ishga tushganda): Debian nomi va rasmi o'rniga NurOS
mkdir -p config/bootloaders
for d in /usr/share/live/build/bootloaders/*; do
  [ -e "config/bootloaders/$(basename "$d")" ] || cp -a "$d" config/bootloaders/
done
find config/bootloaders -type f | sort > "$OUT/bootloader-files.txt"
grep -rlI "Debian GNU/Linux" config/bootloaders | xargs -r sed -i "s|Debian GNU/Linux|${OS_NAME}|g" || true
find config/bootloaders \( -name 'splash.svg.in' -o -name 'splash.svg' \) -exec cp "$ROOT/assets/splash.svg" {} \;
find config/bootloaders -name 'splash.png' -exec cp "$ROOT/assets/splash.png" {} \;

# Bizning paketlar ro'yxati, hook'lar va fayllar
rsync -a "$ROOT/config/" "$WORK/config/"
chmod +x "$WORK"/config/hooks/normal/*.hook.chroot

INC="$WORK/config/includes.chroot"
mkdir -p "$INC/usr/share/$OS_ID" "$INC/usr/share/backgrounds/$OS_ID" \
         "$INC/usr/share/themes" "$INC/usr/share/icons" "$INC/etc/skel/.config"
cp "$ROOT/os.conf" "$INC/usr/share/nuros-os.conf"
cp "$ROOT"/assets/wallpaper.png "$ROOT"/assets/wallpaper-dark.png "$INC/usr/share/backgrounds/$OS_ID/"
cp "$ROOT"/assets/logo-*.png "$ROOT"/assets/logo.svg "$ROOT"/assets/boot-logo.png "$INC/usr/share/$OS_ID/"
for s in 48 64 128 256 512; do
  d="$INC/usr/share/icons/hicolor/${s}x${s}/apps"; mkdir -p "$d"
  cp "$ROOT/assets/logo-$s.png" "$d/${OS_ID}-logo.png"
done
mkdir -p "$INC/usr/share/icons/hicolor/scalable/apps"
cp "$ROOT/assets/logo.svg" "$INC/usr/share/icons/hicolor/scalable/apps/${OS_ID}-logo.svg"

echo "==> 3/5  macOS uslubidagi mavzular yuklanmoqda (WhiteSur, GPL litsenziya)"
# WhiteSur o'rnatuvchisi USER, HOME, TERM va sudo'ni talab qiladi (konteynerda ular bo'lmaydi)
export USER="${USER:-root}" HOME="${HOME:-/root}" TERM="${TERM:-xterm}"
TMP="$(mktemp -d)"
git clone --depth 1 https://github.com/vinceliuice/WhiteSur-gtk-theme.git  "$TMP/gtk"
git clone --depth 1 https://github.com/vinceliuice/WhiteSur-icon-theme.git "$TMP/icons"
git clone --depth 1 https://github.com/vinceliuice/WhiteSur-cursors.git    "$TMP/cursors"
git clone --depth 1 https://github.com/vinceliuice/Fluent-icon-theme.git    "$TMP/fluent"

# GTK + GNOME Shell mavzusi (Apple logotipi o'rniga oddiy belgi)
(cd "$TMP/gtk" && ./install.sh -d "$INC/usr/share/themes" -c Light -c Dark --shell -i simple)
# Ikonkalar
(cd "$TMP/icons" && ./install.sh -d "$INC/usr/share/icons")
# Windows 11 uslubidagi Fluent ikonkalar
(cd "$TMP/fluent" && ./install.sh -d "$INC/usr/share/icons")
# Kursor
cp -r "$TMP/cursors/dist" "$INC/usr/share/icons/WhiteSur-cursors"

if [ ! -d "$INC/usr/share/themes/WhiteSur-$THEME_VARIANT" ]; then
  echo "Xato: WhiteSur mavzusi o'rnatilmadi" >&2; exit 1
fi

# Yangi GNOME ilovalari (libadwaita) uchun mavzu: har bir yangi foydalanuvchiga
if [ -d "$INC/usr/share/themes/WhiteSur-$THEME_VARIANT/gtk-4.0" ]; then
  mkdir -p "$INC/etc/skel/.config/gtk-4.0"
  cp -rL "$INC/usr/share/themes/WhiteSur-$THEME_VARIANT/gtk-4.0/." "$INC/etc/skel/.config/gtk-4.0/"
fi

# Ikonka to'plamidagi "start-here" (Apple) belgilarini o'z logotipimizga almashtirish
find "$INC/usr/share/icons" -path '*WhiteSur*' -name 'start-here*.svg' -print0 2>/dev/null |
  while IFS= read -r -d '' f; do cp "$ROOT/assets/logo.svg" "$f"; done
rm -rf "$TMP"

echo "==> 4/5  OS yig'ilmoqda (30-60 daqiqa)"
lb build 2>&1 | tee "$OUT/build.log"

echo "==> 5/5  Tayyor fayl"
ISO="$(ls -1 "$WORK"/*.iso 2>/dev/null | head -n1 || true)"
if [ -z "$ISO" ]; then
  echo "Xato: ISO yaratilmadi. out/build.log faylini ko'ring." >&2; exit 1
fi
FINAL="$OUT/${OS_ID}-${OS_VERSION}-amd64.iso"
mv "$ISO" "$FINAL"
(cd "$OUT" && sha256sum "$(basename "$FINAL")" > "$(basename "$FINAL").sha256")
echo "Tayyor: $FINAL"
ls -lh "$FINAL"
