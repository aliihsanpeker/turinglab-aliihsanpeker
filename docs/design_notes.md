# TM Tasarım Notları

## TM-1: Unary → Binary Çevirici

### Strateji
**Tekrarlı 2'ye Bölme (Repeated Division by 2)**

Unary sayıyı binary'ye çevirmek için klasik bölme algoritması kullanılır:
- Her turda unary bölümündeki aktif `1`'ler soldan sağa ikişer ikişer çiftlenir.
- İlk `1` → `Y` (yarıya kalacak), ikinci `1` → `X` (kalıcı silinmiş).
- Çifti kalmayan tek bir `1` varsa → `X` yapılır ve binary'ye `1` yazılır (kalan = 1).
- Tüm `1`'ler çiftlendiyse → binary'ye `0` yazılır (kalan = 0).
- Tur sonunda `Y`'ler tekrar `1`'e dönüştürülür → bu yarılanmış sayıdır.
- `1` kalmayınca makine kabul eder.

**Çıktı formatı:** `XXX...X#binary_lsb_first` (LSB en solda)

### Durum Sayısı
**16 durum** kullanılmıştır:

| Durum | Görev |
|-------|-------|
| `q_init` | Başlangıç, boş girdi kontrolü |
| `q_seek_end` | Şerit sonuna git, `#` koy |
| `q_rewind` | Başa dön |
| `q_scan` | İlk aktif `1`'i ara |
| `q_pair` | İkinci `1`'i ara (çift tamamla) |
| `q_fix_odd` | Tek kalan `Y`'yi `X`'e çevir |
| `q_go_hash_1` | `#`'e git (remainder=1) |
| `q_even` | Çift OK, sonraki çifti ara |
| `q_go_end_0/1` | Binary sonuna 0/1 yaz |
| `q_reset` | `#`'e geri dön |
| `q_reset2` | `Y→1` çevir, başa dön |
| `q_empty/2` | Boş girdi → `#0` |
| `q_acc/q_rej` | Kabul / Ret |

### Alfabe
- **Girdi alfabesi:** `{1}`
- **Şerit alfabesi:** `{1, 0, X, Y, #, B}`
  - `X`: kalıcı olarak silinmiş `1`
  - `Y`: bu turda çiftlenen (yarıya kalacak) `1`
  - `#`: unary ve binary bölümlerinin ayracı

### Karmaşıklık (Big-O)
- **Zaman:** O(n · log n) — `log n` tur yapılır (her tur sayıyı yarılar), her turda O(n) tarama.
- **Alan:** O(n + log n) = O(n) — girdi + binary çıktı.

### Hata Ayıklama Hikayesi

**1. Sorun: Sonsuz döngü**
İlk tasarımda tek kalan `1`, `Y` olarak işaretlenip remainder=1 yazıldıktan sonra `Y→1`'e geri çevriliyordu. Bu durumda aktif `1` sayısı hiç azalmıyordu ve makine sonsuz döngüye giriyordu.

**Çözüm:** `q_fix_odd` durumu eklendi. Tek kalan `Y` de `X`'e çevrildi, böylece her turda aktif `1` sayısı kesinlikle azalıyor.

**2. Sorun: Binary çıktı doğrulama**
İlk versiyonda restore aşamasında Y ve X'lerin karışık yönetimi yanlış binary bitler üretiyordu (4 için `0001` yerine `0000` gibi).

**Çözüm:** Çiftleme mantığı basitleştirildi: İlk `1→Y`, ikinci `1→X`. Y'ler tur sonunda `1`'e döner (yarılanmış sayı), X'ler kalıcı kalır.

**3. Doğrulama:**
`verbose=True` ile adım adım izlenerek 0-8 arası tüm sayılar doğrulandı. Örnek: `111 (3) → #11` (LSB-first: 11 = binary 11 = 3 ✓).

## TM-2: İki İkili Sayıyı Karşılaştıran TM (A > B)

### Strateji
**Sağdan Sola (LSB'den MSB'ye) Eşleştirme ve Durum Hafızası**

İki ikili sayıyı ($A$ ve $B$) karşılaştırmak için sayılar üzerinde sola/sağa kaydırma veya eşitleme yapmadan doğrudan sağdan sola basamak eşleştirmesi kullanılır:
- Başlangıçta `#` sembolü bulunur ve ilk durum `q_eq_seek_A` (yani $A = B$ varsayımıyla) olarak ayarlanır.
- Her döngüde $A$'nın en sağdaki taranmamış basamağı bulunur ve okunarak sırasıyla `0` için `X`, `1` için `Y` ile işaretlenir.
- Ardından $B$'nin en sağdaki taranmamış basamağı bulunur ve okunarak `0` için `U`, `1` için `V` ile işaretlenir.
- Karşılaştırılan en son basamaklara göre güncel ilişki güncellenir:
  - $A_i = 1, B_i = 0$ ise $\rightarrow$ `q_gt` (Greater Than / $A > B$) durum grubuna geçilir.
  - $A_i = 0, B_i = 1$ ise $\rightarrow$ `q_le` (Less or Equal / $A \le B$) durum grubuna geçilir.
  - $A_i = B_i$ ise $\rightarrow$ Mevcut ilişki grubu (eq, gt veya le) korunur.
- Basamak sayılarının farklı olması durumu (Örn. öncü sıfırlar veya farklı uzunluklar):
  - **B'nin basamağı biterse:** $A$'nın taranmamış basamaklarında hiç `1` olup olmadığı taranır. Varsa $A > B$ (Kabul), yoksa son durum grubuna göre karar verilir (eğer `gt` grubunda bittiyse kabul, `eq` veya `le` ise ret).
  - **A'nın basamağı biterse:** $B$'nin taranmamış basamaklarında hiç `1` olup olmadığı taranır. Varsa $A > B$ yanlıştır (Ret), yoksa son durum grubuna göre karar verilir.

### Durum Sayısı
**28 durum** kullanılmıştır:

| Durum | Görev |
|-------|-------|
| `q_init` | Başlangıç, `#` konumunu bulma |
| `q_eq_*` | `eq` (Eşitlik) durum grubu ve basamak eşleştirme |
| `q_gt_*` | `gt` ($A > B$) durum grubu ve basamak eşleştirme |
| `q_le_*` | `le` ($A \le B$) durum grubu ve basamak eşleştirme |
| `q_B_empty_*` | $B$'nin basamakları tükendiğinde $A$'nın kalan basamaklarını tarama |
| `q_A_empty_*` | $A$'nın basamakları tükendiğinde $B$'nın kalan basamaklarını tarama |
| `q_acc` / `q_rej` | Kabul / Ret durumları |

### Alfabe
- **Girdi alfabesi:** `{0, 1, #}`
- **Şerit alfabesi:** `{0, 1, #, X, Y, U, V, B}`
  - `X`: $A$'dan taranmış `0`
  - `Y`: $A$'dan taranmış `1`
  - `U`: $B$'den taranmış `0`
  - `V`: $B$'den taranmış `1`
  - `#`: Ayrac sembolü

### Karmaşıklık (Big-O)
- **Zaman:** $O(n^2)$ — Her basamak eşleştirmesinde şerit üzerinde $O(n)$ git-gel yapılır ve $O(n)$ basamak vardır.
- **Alan:** $O(n)$ — Şerit üzerinde ek alan kullanılmaz, girdinin kendi boyutu kadar alan harcanır.

### Hata Ayıklama Hikayesi
- **1. Sorun: Öncü Sıfırların Karşılaştırılması:**
  Farklı uzunluktaki girdilerde (örn. `0010#01`) basamak sayısı az olan taraf bittiğinde doğrudan diğer tarafı daha büyük saymak yanlıştır, çünkü kalan basamaklar sadece `0`'lardan oluşabilir.
- **Çözüm:** `q_A_empty_*` ve `q_B_empty_*` durumları tasarlanarak, basamağı biten tarafın ardından diğer tarafın kalan basamaklarında en az bir adet `1` olup olmadığı (yani sayısal değeri artırıp artırmadığı) kontrol edildi. Bu sayede öncü sıfırlar mükemmel şekilde tolere edildi.

## TM-3: Dizgi Kopyalayıcı (w -> w#w)

### Strateji
**Karakter Karakter İşaretleme ve Sağa Taşıma**

Dizgiyi kopyalamak için her bir karakteri sırayla okuyup kopyalayacağımız yere taşımamız ve orijinal karakterleri bozmamak adına geçici işaretler kullanmamız gerekir:
1. **Boş Girdi:** Eğer girdi boşsa doğrudan `q_acc` durumuna geçerek şeride sadece `#` yazarız.
2. **Ayraç Ekleme:** Boş olmayan girdi durumunda şerit sonuna gidilerek `#` (ayraç) sembolü eklenir ve en sola dönülür.
3. **İşaretleme ve Kopyalama (Scan & Copy):** Soldan sağa taranarak ilk okunmamış karakter bulunur:
   - Eğer `a` ise, `X` ile işaretlenip `q_copy_a` durumuna geçilir.
   - Eğer `b` ise, `Y` ile işaretlenip `q_copy_b` durumuna geçilir.
   - Şeridin en sonuna (ilk boş `B` hücresine) gidilerek ilgili karakter (`a` veya `b`) yazılır.
4. **Geri Dönüş (Return):** Kopyalama yapıldıktan sonra sola doğru gidilerek en son işaretlenen karakter (`X` veya `Y`) bulunur, kafanın konumu bir sağa kaydırılır ve sonraki karakter için işlem tekrarlanır.
5. **Geri Yükleme (Restore):** Tüm karakterler başarıyla kopyalanıp `q_scan` durumunda `#` ayracına ulaşıldığında, sola gidilerek tüm geçici işaretler (`X -> a`, `Y -> b`) eski haline döndürülür ve kabul durumuna (`q_acc`) geçilir.

### Durum Sayısı
**11 durum** kullanılmıştır:

| Durum | Görev |
|-------|-------|
| `q_init` | Başlangıç, boş girdi kontrolü |
| `q_seek_end` | Şerit sonuna git ve `#` koy |
| `q_rewind` | En sola geri dön |
| `q_scan` | İlk okunmamış karakteri ara veya restorasyona geç |
| `q_copy_a` | `'a'` karakterini sağa taşı ve ilk boşluğa yaz |
| `q_copy_b` | `'b'` karakterini sağa taşı ve ilk boşluğa yaz |
| `q_return_a` | `'a'` kopyalandıktan sonra sola dön ve son işaretli karakteri bul |
| `q_return_b` | `'b'` kopyalandıktan sonra sola dön ve son işaretli karakteri bul |
| `q_restore` | İşaretleri temizle (`X -> a`, `Y -> b`) |
| `q_acc` / `q_rej` | Kabul / Ret durumları |

### Alfabe
- **Girdi alfabesi:** `{a, b}`
- **Şerit alfabesi:** `{a, b, X, Y, #, B}`
  - `X`: Kopyalanmış `'a'` işareti
  - `Y`: Kopyalanmış `'b'` işareti
  - `#`: Ayrac sembolü
  - `B`: Boşluk sembolü (Blank)

### Karmaşıklık (Big-O)
- **Zaman:** $O(n^2)$ — $n$ adet karakterin her biri için şeridin sonuna git-gel yapılır. Her git-gel işlemi $O(n)$ adım sürer, bu nedenle toplam zaman $O(n^2)$ olur.
- **Alan:** $O(n)$ — Şerit uzunluğu kopyalanmış dizgi ile birlikte $2n + 1$ boyutuna ulaşır.

### Hata Ayıklama Hikayesi
- **1. Sorun: Sol Sınırda Kafa Taşması:**
  Geri dönüşlerde en sola dönerken kafa 0. indeksin soluna geçtiğinde şerit motorunun `B` (boşluk) eklemesiyle sol sınırda `B` sembolleri birikiyordu. `q_restore` durumunda geri dönerken sol sınırı kaçırmamak gerekiyordu.
- **Çözüm:** `q_restore` durumunda sola doğru ilerlerken en soldaki `B` sembolünü okuduğumuzda işlemin bittiğini anlarız ve kafayı bir sağa kaydırıp `q_acc` durumuna geçeriz. Bu sayede kafa doğru konumda kabul eder ve şerit temiz kalır.


## TM-4: Öğrenci Seçimi (Parantez Kontrolü)

### Strateji
**Eşleşen Kapanış ve Açılış Parantezlerini İşaretleme (Parentheses Matching)**

Verilen parantez dizisinin dengeli olup olmadığını kontrol etmek için şu algoritma uygulanır:
1. **Sağa Doğru Tarama (`q_scan_right`):** Şerit üzerinde en soldan sağa doğru ilerlenerek ilk `')'` (kapanış parantezi) aranır. Bu esnada karşılaşılan `'('` ve önceden işaretlenmiş `'X'` karakterleri üzerinden geçilir.
2. **Kapanış Parantezinin İşaretlenmesi ve Eş Arama (`q_find_matching_left`):** İlk bulduğumuz `')'` karakteri `'X'` yapılarak sola doğru en yakın eşleşen `'('` (açılış parantezi) aranmaya başlanır.
3. **Sola Doğru Arama:** Sol yöne doğru taranırken `'X'` sembolleri atlanır.
   - Eğer `'('` bulunursa, bu karakter `'X'` olarak işaretlenir, yön tekrar sağa (`R`) çevrilir ve sonraki kapanış parantezi için `q_scan_right` durumuna geçilir.
   - Eğer açılış parantezi bulunamadan şeridin solundaki boşluk (`B`) sembolüne ulaşılırsa, kapanış parantezinin bir eşi yok demektir. Girdi reddedilir (`q_rej`).
4. **Arta Kalan Açılış Parantezleri Kontrolü (`q_check_left`):** `q_scan_right` durumunda şerit sonundaki boşluk (`B`) sembolüne ulaşıldığında, şeritteki tüm kapanış parantezlerinin başarıyla eşleştiği anlaşılır. Şimdi ise arta kalan fazladan `'('` (açılış parantezi) olup olmadığını kontrol etmek için sola doğru `q_check_left` durumunda tarama yapılır:
   - Eğer herhangi bir `'('` sembolüne rastlanırsa, açılış parantezi fazladır. Girdi reddedilir (`q_rej`).
   - Eğer sol sınıra (`B` sembolüne) hiçbir `'('` ile karşılaşılmadan ulaşılırsa, tüm parantezler mükemmel şekilde eşleşmiş demektir. Makine kabul durumuna (`q_acc`) geçerek durur.

### Durum Sayısı
**5 durum** kullanılmıştır:

| Durum | Görev |
|-------|-------|
| `q_scan_right` | Sağa doğru ilk kapanış parantezini (`')'`) ara veya şerit sonuna git |
| `q_find_matching_left` | Sola doğru en yakın açılış parantezini (`'('`) ara |
| `q_check_left` | Tarama bittiğinde, arta kalan fazladan `'('` olup olmadığını sola doğru kontrol et |
| `q_acc` / `q_rej` | Kabul / Ret durumları |

### Alfabe
- **Girdi alfabesi:** `{"(", ")"}`
- **Şerit alfabesi:** `{"(", ")", "X", "B"}`
  - `X`: Eşleşmiş ve işaretlenmiş parantez sembolü
  - `B`: Boşluk sembolü (Blank)

### Karmaşıklık (Big-O)
- **Zaman:** $O(n^2)$ — En kötü durumda (örn. `((((()))))`), her bir kapanış parantezi için şerit üzerinde sola ve tekrar sağa $O(n)$ adım git-gel yapılır. $n/2$ adet parantez çifti için toplam adım sayısı $O(n^2)$ olur.
- **Alan:** $O(n)$ — Şerit üzerinde ek bir alan kullanılmaz. Girdi uzunluğu kadar alan ($n$) yeterlidir.

### Hata Ayıklama Hikayesi
- **1. Sorun: Boş Girdi Durumu:**
  Boş girdi verildiğinde makinenin bunu doğrudan kabul etmesi gerekiyordu.
- **Çözüm:** Başlangıç durumu olan `q_scan_right` doğrudan ilk hücrede `B` sembolünü okuduğunda `q_check_left` durumuna geçecek ve sol sınırda tekrar `B` okunduğunda `q_acc` durumuna dallanacaktır. Böylece boş dizgi sorunsuz bir şekilde kabul edildi.
- **2. Sorun: Sol Sınırda Kafa Taşması ve Yeni Boşluk Eklenmesi:**
  Sola doğru `q_find_matching_left` veya `q_check_left` ile ilerlerken kafa 0. indeksin soluna geçtiğinde, motor otomatik olarak `B` ekleyip kafayı 0. indekste tutmaktadır. Bu durum, sol sınırda `B` kontrolünü yaparken doğru algılanmalıdır.
- **Çözüm:** Sola doğru hareketlerde `B` okunduğunda sola gitmeyi bırakıp sağa hareket ederek ilgili kabul veya ret durumlarına geçiş yapılması sağlandı. Bu sayede sonsuz döngüler engellendi ve testler başarıyla geçti.



