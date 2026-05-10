# TuringLab Projesi Yapılacaklar Listesi

Bu liste, TuringLab Öğrenci El Kitabı'ndaki aşamalara göre projenin kolayca takip edilebilmesi için oluşturulmuştur. Her bir görev ödev amacı doğrultusunda detaylandırılmıştır.

## 📌 Hafta 1 (4 – 10 Mayıs): Proje Kurulumu ve TM Motoru (Bölüm 1)
- [X] **GitHub Kurulumu (Hafta 1 Cuma'ya kadar)**
  - [X] GitHub'da `turinglab-{ad}{soyad}` adında **private** (gizli) bir repo oluştur.
  - [X] Ahmet Erharman Hoca'yı collaborator (okuma izni ile) olarak ekle.
  - [X] Öğrenci El Kitabı içeriğini (veya proje tanıtımını) `README.md` olarak repoya ekle, başına kendi adını yazıp ilk commit'i at.
  - [X] Repo URL'sini ders yönetim sistemine yapıştır.
  - [X] Gereksiz dosyaların (örn. `__pycache__`, `venv`) git'e yüklenmemesi için `.gitignore` dosyası oluştur.
  - [X] Bağımlılıkları içeren `requirements.txt` dosyasını oluştur (Sadece `PyYAML` ve `pytest` eklenmeli).
- [X] **TM Motoru Geliştirimi (50 Puan)**
  - [X] `turinglab/tm_engine.py` dosyasını oluştur ve `TuringMachine`, `Tape` sınıflarını yaz.
  - [X] YAML parser'ı yaz: Verilen YAML dosyalarını okuyabilecek yapı kur. Hatalı YAML durumunda `ValueError` döndür.
  - [X] `run()` metodunu geliştir. Makinenin durumunu doğru yönet (`no_transition`, `accept` ve `timeout` / `max_steps`).
  - [X] Yapılan her adımın `history` içerisine doğru bir şekilde kaydedildiğinden emin ol.
  - [X] `verbose=True` modunda konsola köşeli parantez içinde kafa konumu belirten şartnameye uygun çıktı bastır.
- [ ] **TM Motoru Testlerinin Yazılması**
  - [X] `tests/test_tm_engine.py` dosyasını oluştur.
  - [ ] En az 3 farklı TM için 5'er farklı girdi ile doğru çalıştığını doğrulayan testler yaz.
  - [ ] Timeout durumunun beklendiği gibi çalıştığını test et.
  - [ ] Hatalı YAML dosyalarında hata (ValueError) fırlatıldığını test et.
  - [ ] `verbose=True` çıktısının doğru formatta olduğunu test et.
  - [ ] (Özetle en az 8 adet başarılı geçen test fonksiyonu olmalı.)

## 📌 Hafta 2 (11 – 17 Mayıs): TM Tasarım Atölyesi (Bölüm 2)
- [X] `machines/` dizini, `tests/test_machines.py` ve `docs/design_notes.md` dosyalarını oluştur.
- [ ] **TM-1: Unary → Binary Çevirici (111 → 11)**
  - [ ] `machines/unary_to_binary.yaml` dosyasını tasarla.
  - [ ] `test_machines.py` dosyasına en az 5 adet test (2 kabul, 2 ret, 1 kenar durum) ekle.
  - [ ] `design_notes.md` dosyasına strateji, durum sayısı, alfabe, karmaşıklık (Big-O) ve hata ayıklama hikayesini yaz.
- [ ] **TM-2: İki İkili Sayıyı Karşılaştıran TM (Örn: 1011#1100)**
  - [ ] `machines/binary_compare.yaml` dosyasını tasarla (ilk sayı büyükse kabul, değilse ret).
  - [ ] `test_machines.py` dosyasına en az 5 adet test (2 kabul, 2 ret, 1 kenar durum) ekle.
  - [ ] `design_notes.md` dosyasına strateji, durum sayısı, vb. gerekli bilgileri ekle.
- [ ] **TM-3: Dizgi Kopyalayıcı (abba → abba#abba)**
  - [ ] `machines/string_copy.yaml` dosyasını tasarla.
  - [ ] `test_machines.py` dosyasına en az 5 adet test (2 kabul, 2 ret, 1 kenar durum) ekle.
  - [ ] `design_notes.md` dosyasına strateji, durum sayısı, vb. gerekli bilgileri ekle.
- [ ] **TM-4: Öğrenci Seçimi (Kendi Tasarımın)**
  - [ ] El kitabındaki seçeneklerden birini (örn: 4'e bölünebilirlik, anagram, parantez kontrolü) seç ve `machines/student_choice.yaml` olarak tasarla.
  - [ ] `test_machines.py` dosyasına en az 5 adet test (2 kabul, 2 ret, 1 kenar durum) ekle.
  - [ ] `design_notes.md` dosyasına strateji, durum sayısı, vb. gerekli bilgileri ekle.

## 📌 Hafta 3 (18 – 22 Mayıs): Demo Video, Rapor ve Teslim (Bölüm 3)
- [ ] **Mini-Rapor (REPORT.md) Yazımı (15 Puan)**
  - [ ] Kök dizinde `REPORT.md` oluştur (Yaklaşık 3-5 sayfa).
  - [ ] 1. Giriş: Projenin amacı ve TuringLab'ın tanımı.
  - [ ] 2. Mimari: Kod yapısı ve alınan teknik tasarım kararları (şerit veri yapısı vb.).
  - [ ] 3. Tasarlanan TM'ler: 4 makinenin özeti ve en zorlandığın makine.
  - [ ] 4. Kavramsal Tartışma: Belirtilen 3 kavramsal sorudan 1'ini seçip cevapla (~250 kelime).
  - [ ] 5. Sınırlar ve İleri Çalışma: Eksikler ve "1 hafta daha olsa ne yapardın" özeti.
  - [ ] 6. Kaynakça: Kullanılan tüm dış kaynakları belirt.
- [ ] **Demo Videosu Hazırlığı**
  - [ ] Ekran kaydı programı (OBS, ShareX, Loom vb.) kullanarak 5–8 dakikalık HD video çek.
  - [ ] Senaryo: Açılış (45 sn) -> Canlı Demo ve YAML gösterimi (2-3 dk) -> En Sevilen Tasarım Kararı (1-2 dk) -> Bonus/Kapanış (1 dk).
  - [ ] Videoyu `docs/demo_video.mp4` olarak repoya ekle veya YouTube'a liste dışı yükleyip linkini `README.md`'ye yapıştır.

## 🚀 Ekstra: Bonus Görevler (Opsiyonel - Maks. +20 Puan)
- [ ] **Bonus A (+8 Puan):** `turinglab/multi_tape.py` (Çok-Şeritli TM motoru). YAML'a `num_tapes` ekle ve 3-şeritli makine tasarla.
- [ ] **Bonus B (+8 Puan):** `turinglab/ntm.py` (Non-Deterministic TM motoru). BFS ile ağaç araması yapacak NTM tasarla.
- [ ] **Bonus C (+4 Puan):** Tek/çok şeritli TM'leri karşılaştıran adım grafiği çizdir (`docs/comparison.png`). Rapora yorum ekle.
- [ ] **Bonus D (+5 Puan):** `turinglab/visualizer.py` geliştirerek çalışmanın her adımını PNG olarak üret (Pillow kullanarak).

## 🚩 Teslim Aşaması ve Kurallar
- [ ] 18 gün boyunca projeye düzenli aralıklarla **anlamlı (anlaşılır mesajlarla)** küçük commit'ler atıldığından emin ol (tek bir büyük commit eksi puan getirir).
- [ ] 22 Mayıs 2026 Cuma 23:59 tarihinden önce projeye `final` adında bir tag/release çık.
- [ ] **Son Tarih:** 22 Mayıs 23:59'dan sonra repoda hiçbir işlem yapma (Geç teslimler not kesintisine uğrar).
