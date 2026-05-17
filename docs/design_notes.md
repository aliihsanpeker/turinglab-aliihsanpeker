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
