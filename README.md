# ✈️ Air Traffic Control (ATC) Simulation

A 2D Air Traffic Control simulation built with Python & Pygame.  
*Python ve Pygame kullanılarak geliştirilmiş 2B Hava Trafik Kontrol simülasyonu.*

<p align="center">
  <img src="screenshots/gameplay.png" alt="Gameplay / Oynanış" width="720">
</p>

<p align="center">
  <img src="screenshots/menu.png" alt="Main menu / Ana menü" width="360">
</p>

---

## 🇬🇧 English

### 📌 Overview
An interactive 2D Air Traffic Control simulation. Guide incoming aircraft safely onto the runways while managing wind drift, storms, fuel levels, runway closures and traffic density, all on a realistic radar screen.

### ✨ Key Features
* **Career & Endless Modes:** Progress through 5 daily shifts with rising landing targets, or play Endless mode (unlocked from the start) for a high score.
* **5 Aircraft Types:**

| Type | From day | Behaviour | Reward |
|---|---|---|---|
| Airliner | 1 | Balanced passenger jet | $100 |
| Cessna | 1 | Slow and agile, strongly affected by wind | $80 |
| Heavy (A380) | 2 | Turns slowly, large collision zone, cannot use the short runway | $200 |
| Helicopter | 2 | Very slow, lands from any heading, can use the helipad | $60 |
| Fighter Jet | 3 | Very fast, low fuel | $250 |

* **Two Runways:** Main runway 09/27, plus short runway 18/36 from day 3.
* **Hospital Helipad:** Only helicopters can land here.
* **Runway Closures (NOTAM):** Runways close temporarily due to random events.
* **Storm Cells:** Drift with the wind. Aircraft inside are shaken off course and burn extra fuel.
* **Holding & Speed Control:** Put aircraft in a holding pattern or change their speed to manage traffic.
* **Fuel & MAYDAY:** Low-fuel aircraft trigger alerts and pay a bonus when landed. Landing into the wind pays a headwind bonus.
* **Tower Shop & Upgrades:** Precision Radar, Wind Shield (reduces wind drift and storm turbulence), Autopilot Assist, Time Bender (slow motion).
* **Realistic Radar:** Terrain, coastline, range rings, rotating sweep, ILS approach paths and waypoints.
* **Audio System:** Sound effects for selection, landing, collision and emergency alarms.

### 🎮 Controls
| Key | Action |
|---|---|
| Left click | Select an aircraft |
| ← / → | Steer the selected aircraft |
| ↑ / ↓ | Speed up / slow down |
| H | Toggle holding pattern |
| SPACE | Time Bender (if purchased) |
| F | Toggle fullscreen |
| N | Start next shift (in the shop) |
| R | Back to menu after Game Over |
| ESC | Main menu |

### 🛬 Landing Rules
* While over a runway, the aircraft must fly parallel to it: heading 075–105 or 255–285 for 09/27, 345–015 or 165–195 for 18/36.
* Helicopters can land from any heading.
* Closed runways and banned types (Heavy on the short runway) cannot land.
* A collision or an aircraft running out of fuel ends the game.

### 💻 How to Install & Play
Requires Python 3.10 or newer.
```bash
git clone https://github.com/GoktugAkardere/atc-flight-simulation.git
cd atc-flight-simulation
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 main.py                 # Windows: python main.py
```

---

## 🇹🇷 Türkçe

### 📌 Genel Bakış
Python ve Pygame ile geliştirilmiş bir hava trafik kontrol simülasyonu. Amacınız, hava sahasına giren uçakları birbirine çarptırmadan ve yakıtları bitmeden pistlere güvenle indirmek. Bunu yaparken rüzgâr, fırtınalar, kapanan pistler ve yoğun trafikle başa çıkmanız gerekiyor.

### ✨ Özellikler
* **Kariyer ve Sonsuz Mod:** 5 günlük vardiyada iniş hedeflerini tamamlayarak ilerleyin ya da baştan açık olan Sonsuz Mod'da rekor kırın.
* **5 Uçak Tipi:**

| Tip | Hangi günden itibaren | Özelliği | Ödül |
|---|---|---|---|
| Airliner | 1 | Dengeli yolcu jeti | $100 |
| Cessna | 1 | Yavaş ve çevik, rüzgârdan çok etkilenir | $80 |
| Heavy (A380) | 2 | Ağır döner, çarpışma alanı büyük, kısa piste inemez | $200 |
| Helikopter | 2 | Çok yavaş, her yönden iner, helipadi kullanabilir | $60 |
| Fighter Jet | 3 | Çok hızlı, yakıtı az | $250 |

* **İki Pist:** Ana pist 09/27. 3. günden itibaren kısa pist 18/36 açılıyor.
* **Hastane Helipadi:** Yalnızca helikopterler inebiliyor.
* **Pist Kapanmaları (NOTAM):** Pistler rastgele olaylarla kısa süreliğine kapanabiliyor.
* **Fırtına Hücreleri:** Rüzgârla sürükleniyor. İçinden geçen uçak sarsılıyor ve fazladan yakıt yakıyor.
* **Holding ve Hız Komutu:** Uçakları bekletip ya da hızlarını değiştirip trafiği düzenleyebiliyorsunuz.
* **Yakıt ve MAYDAY:** Yakıtı azalan uçaklar uyarı veriyor ve indirilince bonus kazandırıyor. Rüzgâra karşı iniş de ek bonus veriyor.
* **Kule Mağazası:** Hassas radar, rüzgâr kalkanı (rüzgâr ve fırtına etkisini azaltır), otopilot ve zamanı yavaşlatma.
* **Gerçekçi Radar:** Arazi, kıyı şeridi, menzil halkaları, dönen tarama ışını, ILS yaklaşma hatları ve waypoint'ler.
* **Ses Efektleri:** İniş, seçim, alarm ve çarpışma sesleri.

### 🎮 Kontroller
| Tuş | İşlev |
|---|---|
| Sol tık | Uçak seç |
| ← / → | Seçili uçağı döndür |
| ↑ / ↓ | Hızlandır / yavaşlat |
| H | Holding (bekleme) aç/kapat |
| BOŞLUK (Space) | Zamanı yavaşlat (mağazadan alındıysa) |
| F | Tam ekran |
| N | Mağazadan sonraki vardiyaya geç |
| R | Oyun bittiğinde menüye dön |
| ESC | Ana menü |

### 🛬 İniş Kuralları
* Uçak pistin üzerindeyken pist yönüne paralel uçmalı. 09/27 için yön 075–105 ya da 255–285, 18/36 için 345–015 ya da 165–195 olmalı.
* Helikopterler her yönden inebilir.
* Kapalı piste ve yasaklı tipe (kısa piste Heavy) iniş yapılamaz.
* İki uçak çarpışırsa ya da bir uçağın yakıtı biterse oyun biter.

### 💻 Kurulum ve Çalıştırma
Python 3.10 ya da daha yeni bir sürüm gerekiyor. Yukarıdaki komutları kullanın. Depoyu ZIP olarak da indirebilirsiniz; klasöre girip `pip install -r requirements.txt` ve ardından `python3 main.py` çalıştırmanız yeterli.

---

### 📁 Project Structure / Dosya Yapısı
| File | Contents |
|---|---|
| `main.py` | Game loop, controls, scoring, landing logic |
| `aircraft.py` | Aircraft types, movement, holding, speed, drawing |
| `runways.py` | Runways, helipad, runway closures |
| `weather.py` | Wind and storm cells |
| `ui.py` | Radar background, menu, HUD, shop, sounds |
