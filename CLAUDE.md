# Nota untuk Claude

Baca `README.md` dulu untuk visi, keputusan teknikal dan pelan fasa projek ni.

## Tentang pemilik projek
- Ni **projek hobi**. Pemilik nak **belajar perlahan-lahan**, bukan siapkan cepat.
- Bahasa: **Bahasa Melayu santai**. Terang dengan detail, tapi pastikan benda penting jelas nampak penting dan tak tenggelam.
- Pemilik suka faham **konsep di sebalik** sesuatu ("kenapa" dan "macam mana"), guna analogi dan contoh kecil.
- Masih awal dalam coding. Elakkan jargon tanpa penerangan.
- Konteks sebelum ni: dah tengok demo Pulau Pelita (open world three.js, base yang nak diguna), perbandingan dengan Minecraft, konsep aset, sistem koordinat, real-time rendering, dan apa yang mustahil dalam bidang game.

## Susunan kod
- Kod dipecah jadi ES modules dalam `js/` (satu topik satu fail, lihat jadual dalam README). `index.html` cuma HTML, CSS dalam `css/gaya.css`.
- Nilai yang diubah oleh banyak fail disimpan dalam objek: `ride` (speed/steer/lean/shake, dalam tunggang.js), `orbit` (auto/lastInteract, dalam kamera.js), `state` (teras.js).
- Elak import berpusing: input.js/tunggang.js panggil `hooks.onPress()` / `hooks.onCrash()`, main.js sambungkan ke bunyi.js.
- Fail baru atau seksyen baru: letak dalam fail topik yang sesuai, atau buat fail baru dan import dari main.js. Jangan kembalikan semua ke index.html.

## Cara kerja dalam repo ni
- Kod **dikomen dalam Bahasa Melayu**, ikut seksyen, supaya pemilik boleh belajar dengan membaca.
- Satu langkah kecil yang **boleh dimain** setiap kali. Elak buat banyak sistem serentak.
- Ikut **Peraturan projek** dalam README: takde jenama sebenar, takde aset dari game lain, kredit OSM, server pegang duit.
- Fasa 1 dipecah kecil (1a, 1b, 1c, 1d). Lihat jadual dalam README. **1a dan 1b dah siap**: `js/tunggang.js` (input → fizik: laju, stereng, belok, gerak, condong → kamera kejar).
- 1c siap: pemilik tala `SPEC` sendiri (nilai sekarang pilihan dia, jangan tukar tanpa tanya). Pelanggaran guna `COLLIDERS` (bulatan {x,z,r}) + `collide()`; kedai/tembok laut masih clamp z.
- 1d siap: gelung `LOOP_ROAD` (CatmullRom) keliling tasik `LAKE`, simpang `JUNCTIONS` x=-44 & 60, pokok InstancedMesh, `groundY()` untuk kaki lima/tasik. Diilhamkan dari suasana Ayer Keroh (pilihan pemilik), bukan peta sebenar.
- Fasa 1 siap. **Fasa 2 (multiplayer) sedang berjalan**, hosting dipilih: Render percuma (`render.yaml`). 2a: `server/index.js` (bilik `lepak`, mesej `gerak`/`rupa`, state `players`), `js/multiplayer.js` (hantu = pemain lain, belum interpolation).
- Versi dikunci: server colyseus 0.15.57 + @colyseus/schema 2.0.37; pelanggan colyseus.js **0.15.26** (0.15.28 dist rosak untuk browser, ada require Node).
- Test multiplayer dalam container: jalankan server tempatan, Playwright `page.route` colyseus.js ke salinan npm (jsdelivr diblok).
- GitHub Pages dah hidup dari `main`: https://amirluqman1.github.io/Projek-hobi/ . Cara kerja: kerja baru dalam branch, pemilik test guna raw.githack.com/amirluqman1/projek-hobi/<branch>/index.html, kemudian merge ke `main`.
- Bunyi enjin: `js/bunyi.js` (Web Audio, `ENGINE` per kenderaan, gear dari pecahan `SPEC.top`). Audio cuma boleh mula dalam tekanan butang (`initAudio()`).
- Pemilik tengah belajar Blender untuk design kapcai sendiri (mungkin kitbash dari model CC0).
- Model Blender pertama: **Senja SR** (`models/`, kenderaan `senja`), dibina guna `bpy` (pip install bpy dalam venv; Blender 5.3 jalan headless dalam container). Dimuat oleh `buildSenja()` dalam kenderaan.js guna THREE.GLTFLoader (r128 examples/js). Moto dikenal guna `userData.bike`, roda model Blender pusing ikut paksi X (`spinAxis:'x'`, `spinWheels()`). Model baru dari pemilik: ikut peraturan nama objek/material dalam README.
- Gambar rujukan pemilik ada jenama sebenar: buat versi rekaan, jangan salin logo/nama model.
- Nota test: cdnjs & jsdelivr diblok dalam container cloud. Untuk test dengan Playwright: `python3 -m http.server 8000` (modules tak jalan atas file://), ambil `three@0.128.0` (termasuk examples/js/loaders/GLTFLoader.js) & `colyseus.js@0.15.26` dari npm dan `page.route` ke fail tu.
