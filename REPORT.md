# TuringLab Proje Raporu: Turing Makineleri Simülatörü ve Makine Tasarımlarım

## 1. Giriş
Bu projede temel amacım, teorik bilgisayar biliminin en temel ve sarsıcı kavramlarından biri olan Turing Makinelerini (TM) pratik, kodlanabilir ve doğrulanabilir bir simülatör (TuringLab) aracılığıyla hayata geçirmekti. Alan Turing tarafından 1936 yılında ortaya atılan bu soyut hesaplama modeli, modern bilgisayarların sınırlarını ve nelerin hesaplanabilir olup olmadığını belirleyen evrensel bir şablondur.

Geliştirdiğim **TuringLab**, Python tabanlı dinamik ve genişletilebilir bir Turing Makinesi simülatörüdür. Proje kapsamında yazdığım bu motor; deterministik tek şeritli TM'lerin yanı sıra **çok şeritli TM (Multi-tape TM)** ve **nondeterministik TM (NTM)** modellerini de destekleyen evrensel bir çekirdeğe sahiptir. Geliştirdiğim sistem; YAML biçimindeki esnek makine tanımlarını yükleme, dinamik genişleyen çift yönlü şerit (Tape) üzerinde durum geçişlerini simüle etme, her adımı detaylı bir geçmiş (history) nesnesine kaydetme, Pillow kütüphanesi yardımıyla adımları modern grafik arayüzü kalitesinde görselleştirme ve karmaşıklık analizi yapma kabiliyetlerine sahiptir. Bu raporda; projemin yazılım mimarisini, bu süreçte aldığım kritik teknik kararları, tasarladığım Turing makinelerinin işleyiş stratejilerini, hesaplama teorisi bağlamında kavramsal bir tartışmayı ve projenin sınırları ile ileriye dönük geliştirme yollarımı detaylı bir şekilde ele alıyorum.

---

## 2. Mimari
TuringLab projesini, modüler, genişletilebilir ve temiz kod prensiplerine uygun bir mimari üzerine kurdum. Dosya yapısını ve bileşenlerin sorumluluk dağılımını aşağıdaki şekilde tasarladım:

### 2.1. Dosya ve Klasör Yapısı
Proje dizinini, karmaşıklığı en aza indiren ve herkes tarafından kolayca anlaşılabilecek sadelikte planladım:
- `turinglab/`: Simülatörümün çekirdek mantığını barındıran paket dizini.
  - `tm_engine.py`: Turing Makinesi motoru, dinamik şerit veri yapısı (`Tape`), durum konfigürasyonları (`Configuration`) ve çalışma sonuçları (`RunResult`) sınıflarını barındıran temel dosyam.
  - `multi_tape.py`: Çok şeritli Turing Makinesi motoru (`MultiTapeTuringMachine`) sınıfını barındıran ek bileşenim. (Bonus A)
  - `ntm.py`: Nondeterministik Turing Makinesi motoru (`NondeterministicTM`) sınıfını barındıran ek bileşenim. (Bonus B)
  - `visualizer.py`: Pillow tabanlı, simülasyon adımlarını görsel PNG'lere dönüştüren modülüm. (Bonus D)
- `machines/`: Tasarladığım makinelerin durumlarını, geçiş tablolarını ve alfabelerini barındıran YAML dosyalarım.
  - `unary_to_binary.yaml`: Unary'den Binary'ye çeviren deterministic TM tasarımım.
  - `binary_compare.yaml`: İki ikili sayıyı karşılaştıran (A > B) deterministic TM tasarımım.
  - `string_copy.yaml`: Girdi dizgisini kopyalayan (w -> w#w) deterministic TM tasarımım.
  - `student_choice.yaml`: Parantez çiftlerinin dengesini kontrol eden ve öğrenci seçimi olarak tasarladığım TM.
  - `single_tape_anbncn.yaml`: Tek şeritli aⁿbⁿcⁿ dili kabul edicisi.
  - `three_tape_anbncn.yaml`: 3 şeritli aⁿbⁿcⁿ dili kabul edicisi.
  - `ntm_substring_01.yaml`: "01" alt dizgisini arayan NTM tanımlarım.
- `tests/`: Otomatik doğrulama testlerim.
  - `test_tm_engine.py`: Çekirdek motorumun doğruluğunu test eden birim testlerim.
  - `test_machines.py`: Tasarladığım 4 temel makinenin girdi senaryolarını doğrulayan test grubum.
  - `test_multi_tape.py`: Çok şeritli motorumu ve aⁿbⁿcⁿ makinesini test eden test grubum.
  - `test_ntm.py`: Nondeterministik motorumu ve substring bulucu makineyi test eden test grubum.
- `docs/`: Tasarım notlarım ve görsel çıktılarım.
  - `comparison.png`: Tek ve çok şeritli makinelerimin adım sayısı karşılaştırma grafiği.
  - `design_notes.md`: Geliştirdiğim tüm makinelerin detaylı durum tablolarını ve analizlerini içeren tasarım notlarım.
- `compare.py`: Tek ve çok şeritli TM'leri koşturup `comparison.png` grafiğini üreten analiz aracım. (Bonus C)
- `requirements.txt`: Projemin bağımlılık listesi (`PyYAML`, `pytest`, `pillow`, `matplotlib`).
- `REPORT.md`: Projemin akademik ve teknik analizini sunduğum bu rapor.

### 2.2. Teknik Tasarım Kararları ve Veri Yapıları
Simülatör motorumu tasarlarken teorik Turing Makinesi kuralları ile pratik yazılım sınırları arasında köprü kuran şu kararları aldım:

#### A. Dinamik Çift Yönlü Şerit (`Tape` Sınıfı)
Klasik Turing Makinesi tanımında şerit, sonsuz uzunlukta hücrelerden oluşur. Pratik yazılımda sonsuz bir veri yapısı oluşturmak imkansız olduğundan, şerit veri yapısını **dinamik büyüme stratejisi (dynamic expansion)** ile tasarladım:
- Şeridi, başlangıçta kullanıcının girdi dizgisini bir Python listesine dönüştürerek bellek dostu bir şekilde başlatıyorum.
- **Sola Doğru Genişleme:** Turing Makinesi kafası sola (`L`) hareket ettiğinde ve indeks `0`'ın altına düştüğünde, `Tape.move` metodunda listenin en başına dinamik olarak boş sembol (`blank_symbol` veya `'B'`) ekliyorum (`self.content.insert(0, self.blank_symbol)`). Kafa konumunu `0` olarak sabit tutuyorum. Bu sayede makinenin sola doğru sınır tanımadan ilerlemesini sağladım.
- **Sağa Doğru Genişleme:** Kafa sağa (`R`) hareket ettiğinde veya şeridin mevcut uzunluğundan daha büyük bir indekse yazma yapılmak istendiğinde, şeridi otomatik olarak sağ uca boş semboller ekleyerek uzatıyorum (`self.content.extend(...)`).
- Bu tasarım kararımla, bellek israfını önlerken teorideki sonsuz çift yönlü şerit varsayımını mükemmel bir şekilde simüle ettim.

#### B. Hızlı Geçiş Sorgulama ve Durum Yönetimi
Turing Makinesindeki geçiş fonksiyonunu teorideki $\delta(q, s) \rightarrow (q', s', d)$ tanımına uygun olarak kodladım.
- `TuringMachine` sınıfında, YAML dosyasından yüklediğim geçişleri bellekte bir Python sözlüğü (`dict`) üzerinde saklıyorum. Sözlüğün anahtarı olarak `(mevcut_durum, okunan_sembol)` tuple yapısını seçtim.
- Bu sayede her adımda geçiş sorgulama işlemini **$O(1)$ zaman karmaşıklığı** ile gerçekleştiriyor ve simülasyon performansını maksimize ediyorum.

#### C. Çalışma Sonucu ve Adım Geçmişi (Configuration & RunResult)
Hata ayıklamayı ve görsel analizi kolaylaştırmak için her adımın durumunu (`Configuration` veri sınıfı: durum, şerit içeriği, kafa konumu) adım geçmişinde (`history` listesi) saklıyorum. Simülasyon tamamlandığında kabul, ret, geçişsizlik (`no_transition`) veya zaman aşımı (`timeout`) durumlarını detaylı bir `RunResult` nesnesi ile geri döndürüyorum.

#### D. Çok Şeritli TM Simülasyonu (`MultiTapeTuringMachine`)
- Tek şerit yerine, parametrik olarak verilen `num_tapes` adedince bağımsız `Tape` nesnesini paralel olarak yürütecek şekilde tasarımı genişlettim.
- Geçiş fonksiyonu anahtarını `(mevcut_durum, (okunan_sembol_1, okunan_sembol_2, ...))` şeklinde bir tuple yaptım. Her şerit için yazılacak sembolleri ve hareket yönlerini de tuple halinde saklıyorum.
- YAML dosyasında geçiş kuralları okunurken hem liste formatını hem de düz karakter dizilerini otomatik olarak normalize ederek esnek bir kural tanım desteği sağladım.

#### E. Nondeterministik TM Simülasyonu (`NondeterministicTM`)
- Nondeterministik makinelerdeki dallanma davranışlarını simüle etmek amacıyla **Genişlik Öncelikli Arama (Breadth-First Search - BFS)** algoritmasını tercih ettim.
- BFS kullanımı sayesinde, makinenin kabul durumuna ulaşan en kısa yolu kesin olarak bulmasını (eğer kabul yolu mevcutsa) garanti altına aldım ve deterministik olmayan dallarda sonsuz döngüye giren yolların diğer yolları tıkamasını engelledim.
- Arama sırasında bellek patlamasını engellemek adına `max_depth` (maksimum ağaç derinliği) ve `max_branches` (maksimum dallanma katsayısı) sınırları ekledim. Kabul durumuna ulaşıldığında, o yola ait tüm şerit konfigürasyon geçmişini (`accepting_paths`) eksiksiz olarak raporluyorum.

#### F. Pillow Tabanlı Grafiksel Görselleştirici (`visualizer.py`)
- Simülasyon adımlarını sadece konsola yazdırmakla kalmayıp, Pillow kütüphanesi yardımıyla modern bir **Karanlık Tema (Dark Mode)** şablonunda yüksek kaliteli PNG resimleri olarak kaydeden bir yapı kurdum.
- Kafa konumunu sarı renkli hücre ve üstündeki dinamik ok sembolü (▼) ile gösterirken, şerit içeriğini kafa konumu merkez alınarak dinamik olarak kaydıracak şekilde kodladım.
- Kabul durumunu yeşil renkli, ret durumunu ise kırmızı renkli durum kutuları ve alt bilgi başlıkları ile sunarak profesyonel bir görsel deneyim elde ettim.

---

## 3. Tasarladığım Turing Makineleri (TM)
Proje kapsamında 4 farklı probleme karar veren deterministik makine, 1 çok şeritli makine ve 1 nondeterministik makine tasarladım ve YAML formatında tanımladım.

### 3.1. Tasarladığım Makinelerin Özeti

```mermaid
graph TD
    A[Girdi] --> B{Hangi Makine Sınıfı?}
    B -->|Tek Şeritli TM| C[Deterministik TM'lerim]
    B -->|Çok Şeritli TM| D[Multi-Tape TM: three_tape_anbncn.yaml]
    B -->|Nondeterministik TM| E[NTM: ntm_substring_01.yaml]
    
    C --> C1[TM-1: unary_to_binary.yaml]
    C --> C2[TM-2: binary_compare.yaml]
    C --> C3[TM-3: string_copy.yaml]
    C --> C4[TM-4: student_choice.yaml]
```

#### TM-1: Unary → Binary Çevirici (`unary_to_binary.yaml`)
- **Stratejim:** *Tekrarlı 2'ye Bölme (Repeated Division by 2)*. Unary bölümündeki `'1'` sembollerini soldan sağa ikişerli eşleştiriyorum. İlkini geçici olarak `'Y'` (bir sonraki tura kalacak yarım değer) olarak işaretlerken ikincisini `'X'` (kalıcı silinmiş) yapıyorum. Eğer taranan grupta tek bir `'1'` kalırsa, bu remainder = 1 anlamına geliyor ve binary kısmına `'1'` yazıyorum; tümü çiftlendiyse binary kısmına `'0'` yazıyorum. Tur sonunda `'Y'`'leri tekrar `'1'`'e çevirerek döngüyü tekrarlıyorum.
- **Durum Sayısı:** 16 durum (`q_init`, `q_seek_end`, `q_rewind`, `q_scan`, `q_pair`, `q_fix_odd`, vb.).
- **Alfabe:** Girdi: `{1}`, Şerit: `{1, 0, X, Y, #, B}`
- **Zaman Karmaşıklığı:** $O(N \log N)$ — Sayı her adımda yarıya iner ($\log N$ tur), her turda şerit $O(N)$ adım taranır.
- **Alan Karmaşıklığı:** $O(N)$ — Şerit üzerinde girdi boyutu artı ikili çıktı boyutu kadar alan kullanılır.

#### TM-2: İki İkili Sayıyı Karşılaştıran TM (`binary_compare.yaml`)
- **Stratejim:** *Sağdan Sola Eşleştirme ve Durum Hafızası*. İki sayıyı ($A$ ve $B$, örn. `1011#1100`) sağdan sola doğru basamak basamak eşleştiriyorum. Taranan basamakları $A$ tarafında `'X'`/`'Y'`, $B$ tarafında `'U'`/`'V'` ile işaretliyorum. Makinenin iç durumunu, karşılaştırdığım son anlamlı basamakların durumuna göre `q_eq` (eşit), `q_gt` ($A > B$) veya `q_le` ($A \le B$) gruplarına dallandırarak güncelliyorum. Sayı uzunlukları farklı olduğunda öncü sıfırları tolere eden tarama durumları işletiyorum.
- **Durum Sayısı:** 28 durum.
- **Alfabe:** Girdi: `{0, 1, #}`, Şerit: `{0, 1, #, X, Y, U, V, B}`
- **Zaman Karmaşıklığı:** $O(N^2)$ — Her basamak için tüm sayı boyu kadar sağa-sola git-gel yapılır.
- **Alan Karmaşıklığı:** $O(N)$ — Girdinin kapladığı alan dışında ek alan kullanılmaz.

#### TM-3: Dizgi Kopyalayıcı (`string_copy.yaml`)
- **Stratejim:** *Karakter İşaretleme ve Sağa Taşıma*. Orijinal dizgideki karakterleri soldan sağa sırayla okuyorum. `'a'` okuduysam `'X'`, `'b'` okuduysam `'Y'` ile geçici olarak işaretliyorum. Şeridin sonundaki ilk boş hücreye giderek karakteri kopyalıyorum. Geri dönüp bir sonraki karakteri kopyalıyorum. Tüm karakterler kopyalandığında geçici işaretleri eski haline döndürüyorum (`restore` aşaması) ve makine kabul ediyor.
- **Durum Sayısı:** 11 durum.
- **Alfabe:** Girdi: `{a, b}`, Şerit: `{a, b, X, Y, #, B}`
- **Zaman Karmaşıklığı:** $O(N^2)$ — $N$ karakterin her biri için şerit boyunca $O(N)$ uzunluğunda git-gel yapılır.
- **Alan Karmaşıklığı:** $O(N)$ — Sonuç şeridi $2N+1$ boyutuna ulaşır.

#### TM-4: Öğrenci Seçimi - Parantez Kontrolü (`student_choice.yaml`)
- **Stratejim:** *Eşleşen Kapanış ve Açılış Parantezlerini Eşleme*. Şeridi soldan sağa tarayarak ilk kapanış parantezini (`')'`) arıyorum. Bulduğumda `'X'` olarak işaretliyorum ve sola doğru en yakın açılış parantezini (`'('`) arıyorum. Bulursam onu da `'X'` yapıyorum ve süreci tekrarlıyorum. Kapanış parantezleri bittiğinde şeridi sola doğru tarayarak arta kalan fazladan açılış parantezi olup olmadığını doğruluyorum.
- **Durum Sayısı:** 5 durum (`q_scan_right`, `q_find_matching_left`, `q_check_left`, `q_acc`, `q_rej`).
- **Alfabe:** Girdi: `{"(", ")"}`, Şerit: `{"(", ")", "X", "B"}`
- **Zaman Karmaşıklığı:** $O(N^2)$ — Parantez derinliği boyunca şeritte git-gel taranır.
- **Alan Karmaşıklığı:** $O(N)$ — Şerit boyutu sabit kalır.

#### TM-5 (Çok Şeritli): 3 Şeritli aⁿbⁿcⁿ Kabul Edici (`three_tape_anbncn.yaml`)
- **Stratejim:** Birinci şeritteki `'a'` sembollerini ikinci şeride kopyalıyorum. Ardından birinci şeritteki `'b'` sembollerini üçüncü şeride kopyalıyorum. Son olarak, birinci şeritte `'c'` karakterlerini okurken üç şeridi paralel olarak geriye tarayıp karakter adetlerini doğruluyorum.
- **Zaman Karmaşıklığı:** $O(N)$ — Şeritleri paralel yönettiğim için kuadratik yerine lineer sürede çalıştırmayı başardım.

#### TM-6 (Nondeterministik): "01" Alt Dizgisi Bulucu (`ntm_substring_01.yaml`)
- **Stratejim:** Girdi boyunca deterministik olmayan bir şekilde herhangi bir konumda durup "01" alt dizgisini aramaya dallanıyorum. BFS arama ağacım sayesinde eşleşen dallardan biri kabul durumuna ulaştığında kelimeyi doğrudan kabul ediyorum.

---

### 3.2. En Çok Zorlandığım Makine Analizi
Tasarım sürecinde beni en çok zorlayan makine **TM-1: Unary → Binary Çevirici** oldu. 

#### Zorluk Nedenlerim:
1. **Karmaşık Mantıksal Akış:** Sayı sistemleri arasındaki bu dönüşüm, diğer makinelerdeki karakter eşleştirmenin ötesinde, şerit üzerinde dinamik aritmetik işlemler gerçekleştirmeyi gerektiriyordu. 
2. **Durum Patlaması (State Explosion):** Bölme işlemi bittiğinde kalan değerin şeridin sonuna doğru yazılması, bu esnada unary kısmındaki aktif elemanların korunması, taranan elemanların işaretlenmesi ve her turda durumun sıfırlanması (`rewind`) çok sayıda ara durum tanımlamamı zorunlu kıldı.
3. **Sonsuz Döngü Hataları:** Geliştirme aşamamda, tek kalan `'1'` sembolü remainder=1 olarak binary hanesine yazıldıktan sonra `'Y'` olarak bırakılıyordu. Bu durum, aktif eleman sayısının azalmamasına ve makinenin sonsuz döngüye girerek zaman aşımı (`timeout`) almasına yol açıyordu.

#### Çözüm ve Hata Ayıklama Yaklaşımım:
- **Hata Ayıklama Durumu Ekleme:** `q_fix_odd` adında yeni bir durum tanımladım. Bu durum sayesinde, tek kalan `'1'` sembolünü de kalıcı olarak silindiğini belirten `'X'` sembolüne dönüştürdüm. Böylece her turda kalan elendikten sonra aktif unary sembolü sayısının kesin olarak azalmasını garanti ettim.
- **Adım Adım İzleme:** Yazdığım Python simülatörünün `verbose=True` parametresini aktif ederek her durum geçişinde şeridin durumunu ve kafanın konumunu konsoldan izledim, hatalı geçişleri ve eksik YAML kurallarını bu sayede hızlıca tespit ettim.

---

## 4. Kavramsal Tartışma
**Seçilen Soru:** Turing Makinelerinde Şerit Yapısı: Tek şeritli bir Turing makinesi ile çok şeritli (Multi-tape) bir Turing makinesinin hesaplama gücü ve zaman karmaşıklığı açısından karşılaştırılması. Çok şeritli TM'ler, çözülebilir problemleri genişletir mi yoksa sadece pratik bir verimlilik mi sağlar? Church-Turing tezinin bu bağlamdaki rolü nedir?

### Kavramsal Analiz ve Cevabım
Hesaplama teorisinde bir modelin **hesaplama gücü (computational power)**, o modelin tanıyabildiği veya karar verebildiği diller sınıfı ile tanımlanır. Tek şeritli standart bir Turing Makinesi (Single-tape TM) ile çok şeritli bir Turing Makinesi (Multi-tape TM) karşılaştırıldığında, şerit sayısı farkının **hesaplama gücünü kesinlikle değiştirmediğini** görüyorum. Çok şeritli herhangi bir Turing Makinesi, tek bir şerit üzerinde uygun bir kodlama tekniği (örneğin, şerit içeriklerini aralarına özel ayraçlar koyarak tek bir şeride yazmak ve sanal kafaların konumlarını özel işaretlerle izlemek) kullanılarak tamamen simüle edilebilir. Dolayısıyla çok şeritli TM'ler, çözülebilir problemleri genişletmez; çözülemez (undecidable) bir problemi çözülebilir hale getiremezler.

Ancak **zaman karmaşıklığı (time complexity)** açısından çok şeritli makineler muazzam bir pratik ve teorik verimlilik sağlar. Çok şeritli bir makinede $t(n)$ zaman karmaşıklığında çalışan bir algoritma, tek şeritli standart bir makinede simüle edildiğinde en kötü durumda kuadratik bir yavaşlamaya maruz kalarak $O(t(n)^2)$ sürede çalışır. Örneğin, bu projede tasarladığım dizgi kopyalama ($w \rightarrow w\#w$) veya anagram kontrolü gibi diller, 2 şeritli bir TM ile şeritler arasında senkronize kaydırma yapılarak **lineer zamanda ($O(n)$)** çözülebilirken, tek şeritte kafa sürekli şeridin iki ucu arasında git-gel yapmak zorunda kaldığından **kuadratik zamanda ($O(n^2)$)** çözülebilmektedir.

Bu durumun **Church-Turing Tezi** bağlamındaki rolü son derece kritiktir. Church-Turing Tezi, sezgisel olarak "hesaplanabilir" olan her algoritmanın bir Turing Makinesi tarafından hesaplanabileceğini savunur. Şerit sayısı, kafa sayısı, nondeterminizm veya alfabe büyüklüğü gibi mimari varyasyonların hesaplama sınırlarını (computational limits) genişletememesi, Turing Makinesi modelinin ne kadar sağlam, kararlı ve evrensel olduğunu kanıtlar. Çok şeritli TM'ler sadece pratik bir karmaşıklık avantajı sunarak hesaplama modellerinin esnekliğini artırır, ancak evrensel sınırları değiştiremez.

### 4.2. Deneysel Zaman Karmaşıklığı Analizi ve Kıyaslama Grafiğim
Teorik çıkarımları deneysel olarak doğrulamak amacıyla, $a^n b^n c^n$ dilini kabul eden tek şeritli bir Turing Makinesi (`machines/single_tape_anbncn.yaml`) ile 3 şeritli Turing Makinesi (`machines/three_tape_anbncn.yaml`) tasarımlarımı karşılaştırdım. 

Farklı girdi uzunlukları için (n = 0'dan 15'e kadar, yani girdi uzunluğu 0'dan 45'e kadar) yaptığım simülasyonların adım sayılarını ölçtüm ve elde ettiğim verileri `docs/comparison.png` dosyasında görselleştirdim.

![Tek ve Çok Şeritli TM Karşılaştırması](docs/comparison.png)

#### Elde Ettiğim Bulgular ve Yorumlarım:
1. **Tek Şeritli TM (Single-Tape) - $O(N^2)$ Davranışı:**
   - Tek şeritli makinede, kafanın her bir 'a', 'b' ve 'c' karakterini eşlemek için şerit boyunca ileri geri (git-gel) yapması gerekiyordu. 
   - Deneysel verilerimde, $n = 1$ için adım sayısı 8 iken, $n = 5$ için 116, $n = 10$ için 431 ve $n = 15$ için 946 adıma yükseldi. Bu artış eğrisi tam olarak **kuadratik (quadratic)** bir büyüme modelini ($T(N) \approx a N^2 + b N + c$) sergilemektedir.
2. **Çok Şeritli TM (3-Tape) - $O(N)$ Davranışı:**
   - Çok şeritli makinede ise, birinci şeritteki 'a' karakterleri okunurken ikinci şeride kopyalanır, 'b' karakterleri okunurken üçüncü şeride kopyalanır ve son olarak 'c' karakterleri okunurken üç şerit paralel olarak taranarak eşleme tek bir geçişte ($O(N)$) yapılır.
   - Deneysel olarak adım sayısını $n=1$ için 7, $n=5$ için 23, $n=10$ için 43 ve $n=15$ için 63 olarak ölçtüm. Bu durum, adım sayısının girdi boyutu ile **tamamen doğrusal (linear)** olarak arttığını ($T(N) = 4n + 3$, yani $T(N) = \frac{4}{3}N + 3$) açıkça kanıtlamaktadır.
3. **Sonuç:**
   - Bu deneysel analizimle, çok şeritli Turing makinelerinin dile karar verme yeteneği (hesaplama gücü) açısından tek şeritli makinelerle eşdeğer olduğunu, ancak işlem verimliliği (zaman karmaşıklığı) açısından kuadratik bir fark ($O(N^2)$'den $O(N)$'e) yaratarak pratik performansı muazzam ölçüde iyileştirdiğini somut bir şekilde gösterdim.

---

## 5. Sınırlar ve İleri Çalışma
Mevcut TuringLab simülatörüm ve makine tasarımlarım başarıyla çalışmakta, bonus gereksinimler de dahil olmak üzere yazdığım tüm otomatik test senaryolarını başarıyla tamamlamaktadır.

### 5.1. Mevcut Sınırlar (Limitasyonlar)
Simülatör motorumda tek şeridin yanı sıra **Çok Şeritli (Multi-tape)** ve **Nondeterministik (NTM)** modları başarıyla destekledim, Pillow tabanlı adımların görsel çıktısını alma yeteneği ekleyerek "Tek Şerit Sınırlaması" ve "Kullanıcı Arayüzü Yoksunluğu" gibi temel limitasyonları aştım. Ancak halen şu sınırların farkındayım:
1. **Görselleştirici Kapsamı:** Pillow tabanlı `visualizer.py` şu anda sadece deterministic tek şeritli makinelerin simülasyon adımlarını çizmektedir. Çok şeritli ve nondeterministik makinelerin şerit adımlarını görselleştirme yeteneği henüz bulunmamaktadır.
2. **Statik Görsel Çıktı:** Görselleştirici adımları tek tek PNG olarak kaydetmekte, ancak bunları hareketli birer GIF veya MP4 animasyonuna otomatik olarak paketlememektedir.
3. **Detaylı YAML Geçiş Mantığı Doğrulayıcı:** YAML dosyası yüklenirken eksik anahtarlar veya sözdizimi hataları yakalansa da, makinede tanımlanmamış durumlara geçiş yapılması gibi mantıksal kurallar simülasyon esnasında (`run` anında) hata vermektedir. Statik analiz yapan bir doğrulama katmanı (validator) eklenebilir.

### 5.2. "1 Hafta Daha Süre Olsa Yapacaklarım"
Eğer projeyi geliştirmek için fazladan 1 hafta sürem olsaydı, şu hedefleri gerçekleştirmeyi planlardım:
- **GIF/MP4 Animasyon Çıktısı:** `visualizer.py` tarafından üretilen PNG dosyalarını otomatik olarak birleştiren ve tek komutla hareketli bir simülasyon GIF'i veya MP4 videosu üreten bir katman eklerdim.
- **Web Tabanlı Canlı Simülatör Arayüzü:** Streamlit veya React tabanlı modern bir web arayüzü tasarlayarak kullanıcının tarayıcı üzerinden girdi yazıp şerit animasyonunu interaktif olarak oynatabildiği, YAML dosyalarını yükleyip düzenleyebildiği görsel bir geliştirme paneli sunardım.
- **NTM Hesaplama Ağacı Görselleştirici:** Nondeterministik makinenin BFS ile oluşturduğu hesaplama ağacını bir grafik yapısı olarak (Graphviz veya networkx kullanarak) görselleştiren, kabul ve ret eden yolları renklendirerek kullanıcıya sunan bir analiz aracı geliştirirdim.

---

## 6. Kaynakça
Raporun hazırlanmasında ve projenin teorik temellerinin oluşturulmasında aşağıdaki bilimsel ve teknik kaynaklardan yararlandım:

1. **Sipser, M.** (2012). *Introduction to the Theory of Computation* (3rd ed.). Cengage Learning. (Özellikle Bölüm 3: The Church-Turing Thesis ve Bölüm 4: Decidability).
2. **Hopcroft, J. E., Motwani, R., & Ullman, J. D.** (2006). *Introduction to Automata Theory, Languages, and Computation* (3rd ed.). Addison-Wesley. (Çok şeritli TM'lerin simülasyonu ve karmaşıklık analizleri).
3. **Turing, A. M.** (1936). "On Computable Numbers, with an Application to the Entscheidungsproblem". *Proceedings of the London Mathematical Society*, Series 2, Volume 42, pp. 230–265. (Orijinal Turing Makinesi makalesi).
4. **Pillow (PIL Fork) Geliştirici Topluluğu.** *Pillow Documentation - Image & ImageDraw*. [https://pillow.readthedocs.io/](https://pillow.readthedocs.io/)
5. **Matplotlib Geliştirici Topluluğu.** *Matplotlib Styles and Plot Customization Reference*. [https://matplotlib.org/](https://matplotlib.org/)
6. **PyYAML & Pytest Geliştirici Toplulukları.** *Official Documentation and API References*. [https://pyyaml.org/](https://pyyaml.org/) ve [https://docs.pytest.org/](https://docs.pytest.org/)
