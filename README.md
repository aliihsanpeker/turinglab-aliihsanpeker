# TuringLab: Turing Makineleri Simülatörü ve Tasarımları

**Öğrenci Adı Soyadı:** Ali İhsan Peker  
**Öğrenci Numarası:** 233301043  
**Ders:** Otomata Ve Bilişsel Diller Teorisi  
**Bölüm:** Bilgisayar Mühendisliği  
**Değerlendiren:** Ahmet Erharman  


- **Çevrimiçi Sunum İzleme Linki:** [[YouTube Video Linki - Liste Dışı](https://youtu.be/SaSooL7DR28)] 










##  Proje Tanıtımı
**TuringLab**, teorik hesaplama biliminin temel taşı olan Turing Makinelerini simüle eden Python tabanlı dinamik ve evrensel bir motordur. Bu proje kapsamında deterministik tek şeritli modellerin yanı sıra, teorik ve pratik sınırları genişleten gelişmiş özellikler de çekirdek kütüphaneye dahil edilmiştir.

### Proje Yetenekleri
- **Deterministik Tek Şeritli Turing Makinesi (Single-Tape TM):** Esnek ve genişleyen çift yönlü şerit yapısı.
- **Çok Şeritli Turing Makinesi (Multi-Tape TM - Bonus A):** Şeritler arası veri kopyalama ve paralel kafa yönetimi ile karmaşıklığı $O(N^2)$'den $O(N)$'e düşüren çok şeritli simülasyon desteği.
- **Nondeterministik Turing Makinesi (NTM - Bonus B):** Genişlik Öncelikli Arama (BFS) yöntemi kullanarak hesaplama ağacını tarayan ve dallanan hesaplamalardan kabul eden en kısa yolu bulan NTM motoru.
- **Pillow Adım Görselleştirici (Bonus D):** Çalışma anındaki her durumu modern bir karanlık tema tasarımıyla PNG karelerine dönüştüren Pillow tabanlı çizim sistemi.
- **Deneysel Zaman Karmaşıklığı Karşılaştırma Grafiği (Bonus C):** Tek şerit ile çok şeridin adımlarını grafikleyen otomatik matplotlib betiği.

---

##  Repo Yapısı
Öğrenci El Kitabı şartnamesinde belirtilen organizasyona uygun olarak tasarlanan klasör ve dosya düzeni aşağıdadır:

```
turinglab-aliihsanpeker/
├── turinglab/               # Ana Paket
│   ├── __init__.py          # API dışa aktarımları
│   ├── tm_engine.py         # Bölüm 1: Single-Tape TM motoru (Tape, SingleTapeTM, RunResult)
│   ├── multi_tape.py        # (Bonus A) Çok-Şeritli Turing Makinesi motoru
│   ├── ntm.py               # (Bonus B) Nondeterministik Turing Makinesi motoru
│   └── visualizer.py        # (Bonus D) Pillow tabanlı simülasyon görselleştiricisi
├── machines/                # Bölüm 2: Tasarlanmış Turing Makineleri (YAML)
│   ├── unary_to_binary.yaml # TM-1: Unary'den Binary'ye çevirici
│   ├── binary_compare.yaml  # TM-2: İki ikili sayıyı karşılaştıran (A > B) TM
│   ├── string_copy.yaml     # TM-3: Dizgi Kopyalayıcı (w -> w#w)
│   ├── student_choice.yaml  # TM-4: Dengeli parantez kontrolü (Öğrenci seçimi)
│   ├── single_tape_anbncn.yaml  # Tek şeritli aⁿbⁿcⁿ TM'i
│   ├── three_tape_anbncn.yaml   # 3 şeritli aⁿbⁿcⁿ TM'i (Bonus A için)
│   └── ntm_substring_01.yaml    # Alt dizgi "01" arayan NTM (Bonus B için)
├── tests/                   # Otomatik Birim ve Doğrulama Testleri (Pytest)
│   ├── test_tm_engine.py    # Çekirdek motor testleri (en az 8 başarılı senaryo)
│   ├── test_machines.py     # 4 temel TM tasarımının (TM-1, TM-2, TM-3, TM-4) doğrulama testleri
│   ├── test_multi_tape.py   # Çok şeritli TM ve aⁿbⁿcⁿ dili doğrulama testleri
│   └── test_ntm.py          # NTM arama ağacı ve substring bulucu testleri
├── docs/                    # Rapor ve Dokümantasyon
│   ├── design_notes.md      # Tasarım kararları, Big-O analizleri ve hata ayıklama hikayeleri
│   ├── comparison.png       # Tek/Çok Şeritli TM deneysel adım sayısı karşılaştırma grafiği
│   └── demo_video.mp4       # Projenin çalışmasını anlatan demo ekran kaydı videosu
├── compare.py               # Adım sayılarını karşılaştırıp comparison.png'yi üreten betik
├── requirements.txt         # Projenin bağımlılık listesi (PyYAML, pytest, matplotlib, pillow)
├── TuringLab_Todo.md        # Proje aşamaları ve ilerleme kontrol listesi
└── REPORT.md                # Bölüm 3: Projenin akademik ve teknik mini raporu
```

---

##  Kafa Sola Taştığında Alınan Tasarım Kararı (Zorunlu Bildirim)
Öğrenci El Kitabı Sayfa 8'de belirtilen **"Kafa sola taştı (head_position < 0)"** durumuna yönelik kararım ve uygulamam şu şekildedir:
- **Tasarım Tercihi:** Şeridin sol sınırı aşıldığında simülasyonu sonlandırmak veya hata vermek yerine, teorideki **"çift yönlü sonsuz şerit"** varsayımını tam olarak destekleme kararı aldım.
- **Uygulama Mantığı (`tm_engine.py` - `Tape.move`):** Okuma/yazma kafası sola (`L`) hareket ettiğinde ve şeridin sıfırıncı indeksinin soluna geçtiğinde (`head_position < 0`), şerit motoru listenin en başına dinamik olarak boş sembolü (`blank_symbol` örn. `'B'`) ekler (`self.content.insert(0, self.blank_symbol)`). Kafa konumunu ise `0` olarak günceller.
- **Sonuç:** Bu sayede makine, bellek sınırları dahilinde sola doğru hiçbir kesintiye uğramadan sonsuz adımlarla ilerleyebilir ve teorik Turing makinesi kurallarına kusursuz bir şekilde uyar.

---

##  Kullanım Rehberi ve Python API Örnekleri

### 1. Standart Tek Şeritli TM Çalıştırma
```python
from turinglab import SingleTapeTM

# YAML dosyasından makineyi yükleme
tm = SingleTapeTM.from_yaml("machines/unary_to_binary.yaml")

# Simülasyonu koşturma (verbose=True ile adım adım şerit analizi)
result = tm.run("111", max_steps=1000, verbose=True)

print(f"Kabul Edildi mi: {result.accepted}")
print(f"Bitiş Şeridi: {result.final_tape}")
print(f"Toplam Adım: {result.steps}")
```

### 2. Çok Şeritli TM Çalıştırma (Bonus A)
```python
from turinglab.multi_tape import MultiTapeTuringMachine

# 3 şeritli makineyi yükleme
mtm = MultiTapeTuringMachine.from_yaml("machines/three_tape_anbncn.yaml")

# Çalıştırma
result = mtm.run("aabbcc", max_steps=1000, verbose=True)
print(f"Kabul Edildi mi: {result.accepted}")
print(f"Şeritlerin Son Durumu: {result.final_tapes}")
```

### 3. Nondeterministik TM Çalıştırma (Bonus B)
```python
from turinglab.ntm import NondeterministicTM

# NTM makinesini yükleme
ntm = NondeterministicTM.from_yaml("machines/ntm_substring_01.yaml")

# BFS ile en kısa kabul yolunu arama
result = ntm.run("1100010", max_depth=15, max_branches=5, verbose=True)
print(f"Kabul Edildi mi: {result.accepted}")
print(f"Kabul Eden Yol Adımları: {len(result.accepting_paths[0]) if result.accepted else 0}")
```

### 4. Pillow ile Adımları Görselleştirme (Bonus D)
```python
from turinglab import SingleTapeTM
from turinglab.visualizer import visualize_run

tm = SingleTapeTM.from_yaml("machines/string_copy.yaml")
result = tm.run("abba")

# Her simülasyon adımını birer PNG karesi olarak "steps/" klasörüne kaydeder
visualize_run(result, machine_name="Dizgi Kopyalayıcı (TM-3)", output_dir="steps")
```

---

##  Karşılaştırmalı Karmaşıklık Analizi (Bonus C)
Tek şeritli ve çok şeritli Turing makinelerinin işlem verimliliğini doğrulamak adına, kök dizinde bulunan `compare.py` betiğini çalıştırabilirsiniz. Bu betik:
1. $a^n b^n c^n$ girdi dilinde tek şeritli ve 3 şeritli makinelerimizi koşturur.
2. Adım sayılarını ölçüp girdi boyutuyla karşılaştırır.
3. Çıktıyı `docs/comparison.png` olarak modern ve karanlık tema grafik formatında kaydeder.

Bu grafik, çok şeritli makinenin $O(N)$ (lineer) zamanda çalışırken, tek şeritli makinenin kafa git-gelleri yüzünden $O(N^2)$ (kuadratik) karmaşıklık sergilediğini deneysel olarak kanıtlar.

---

##  Testlerin Koşturulması
Yazılan tüm birim testlerini (Single-Tape, Multi-Tape, NTM, YAML parsing, verbose format vb.) otomatik olarak çalıştırmak için pytest kullanabilirsiniz:

```bash
# Tüm testleri çalıştırır
pytest

# Hangi testlerin çalıştığını detaylı görmek için
pytest -v
```