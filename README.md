# NurOS: macOS uslubidagi o'z operatsion tizimingiz

NurOS Debian 13 (Linux) asosida qurilgan, ko'rinishi macOS'ga o'xshatilgan haqiqiy operatsion tizim:
- pastki qismida macOS'dagidek **Dock** paneli bor, yuqorida menyu qatori;
- oyna tugmalari chap tomonda (qizil, sariq, yashil);
- WhiteSur mavzusi, ikonkalari va kursori;
- o'z nomi, logotipi, fon rasmi va yuklanish ekrani bor;
- USB fleshkadan ishga tushadi va **istalgan kompyuterga o'rnatiladi** ("Install NurOS" tugmasi orqali).

Logotip va fon rasmlari `tools/make_assets.py` orqali yig'ish vaqtida chiziladi.

Nomni o'zgartirish uchun `os.conf` faylini oching va `OS_NAME` hamda `OS_ID` qatorlarini tahrirlang.

---

## 1-yo'l: GitHub orqali yig'ish (Linux kerak emas, tavsiya etiladi)

1. https://github.com saytida bepul akkaunt oching.
2. Yuqori o'ng burchakdagi **+** tugmasini bosing, so'ng **New repository** ni tanlang. Nomiga `NurOS` deb yozing, **Public** ni tanlang va **Create repository** ni bosing.
3. **uploading an existing file** havolasini bosing. Shu papkadagi barcha fayl va papkalarni sudrab tashlang, so'ng **Commit changes** ni bosing.
   - Muhim: `.github` papkasi yashirin bo'lgani uchun yuklanmay qolishi mumkin. Bunday holda **Add file**, keyin **Create new file** ni bosing, nomiga `.github/workflows/build-iso.yml` deb yozing va shu nomdagi faylning ichidagi matnni nusxalab joylashtiring.
4. **Actions** bo'limiga o'ting, chapdan **NurOS ISO yig'ish** ni tanlang, so'ng **Run workflow** tugmasini bosing.
5. Taxminan 40–90 daqiqa kuting. Yashil belgi chiqqach, ish nomini bosing. Sahifa pastidagi **Artifacts** bo'limidan **NurOS-ISO** ni yuklab oling va zip faylni oching. Ichida `nuros-1.0-amd64.iso` bo'ladi.

## 2-yo'l: O'z kompyuteringizda yig'ish

Debian 13 o'rnatilgan kompyuter yoki VirtualBox'dagi virtual mashina kerak (diskda kamida 30 GB bo'sh joy bo'lsin):
```
sudo ./build.sh
```
Tayyor ISO `out/` papkasida paydo bo'ladi.

---

## ISO'ni sinab ko'rish (xavfsiz)
Avval **VirtualBox**da sinab ko'ring:
1. Yangi virtual mashina yarating: turi Linux, versiyasi Debian (64-bit), xotirasi 4 GB, diski 25 GB.
2. ISO faylni ulang va ishga tushiring. **EFI** ni yoqib ham, o'chirib ham sinab ko'ring.

## Haqiqiy kompyuterga o'rnatish
1. ISO'ni **balenaEtcher** yoki **Rufus** (DD rejimida) yordamida USB fleshkaga yozing (kamida 8 GB).
2. Kompyuterni fleshkadan yuklang (odatda F12, F9 yoki Esc tugmasi bilan).
3. Ish stoli ochilgach, Dock'dagi **Install NurOS** ni bosing.

> ⚠️ O'rnatish paytida diskdagi ma'lumotlar o'chib ketishi mumkin. Avval muhim fayllaringizdan nusxa oling.
> NurOS faqat Intel va AMD (x86-64) kompyuterlarida ishlaydi. Apple M-seriyali Mac'larda ishlamaydi.

## Litsenziyalar
Debian, GNOME va WhiteSur mavzusi ochiq kodli dasturlardir (GPL va boshqa erkin litsenziyalar), shuning uchun ularni o'zgartirib tarqatish ruxsat etilgan. NurOS tarkibida Apple yoki Microsoft kodi ham, logotipi ham yo'q.
