---
name: shorts-trends
description: Find evidence-backed English 3D Shorts topics, distinguish rising demand from calendar opportunities, and evaluate hooks and retention. Use for Turkish or English trend reports and topic selection.
---

# Trend ve konu seçimi

Education (Eğitim) kanalına uygun adaylar seç. Her adayda bir öğrenme hedefi ve 3D ile görünür kılınabilen bir neden-sonuç ilişkisi ver. Sırf gündemde olması yeterli değildir. Kategoriden RPM sıralaması çıkarma.

Varsayılan pazarlar ABD, Almanya, Avusturya ve İsviçre, anlatım İngilizce ve Almanca, rapor Türkçe. Ücretli hizmet kullanma. Tarama isteği tek başına çekim, kurulum veya yayın izni vermez.

## Kanıt

- Mevcut bir depo çalışma alanında Python varsa kökten python -B trends.py --geo US çalıştır. DE, AT ve CH için --geo kodunu değiştir. Her ülkenin arama sinyalini ayrı göster. DE, AT ve CH aynı Almanca Wikipedia verisini kullandığı için bunu yalnız bir kez say. Her iki dildeki veriler küreseldir. İngilizce ve Almanca Shorts ara. Her öneriye iki dilde doğal, kısa birer açılış ekle. Standart çıktı JSON'dur. Kurulum, anahtar veya veri dosyası gerekmez. Çalışma alanı yoksa web üzerinden eşdeğer araştırma yap. Kaynaklar erişilemezse veri uydurma.
- Google Trending Now son 48 saatlik sınırlı bir akıştır. Yaklaşık trafik etiketleri sinyaldir. İngilizce Wikipedia tüm ülkeleri kapsar. Son beş tamamlanmış UTC gününde en çok okunan 1000 makaleyi tara. Son tablonun 48 saatten eski olması durumunda kullanma. Liste dışı değerleri sıfır kabul etme.
- Son gün / önceki en az iki gözlemin medyanı ≥ 1,25 ise adayı incele. Bu bir editoryal tarama eşiğidir. İzlenme beklentisi değildir. Eksik günler varsa gözlem sayısını açıkla. Aynı kelimenin farklı anlamlarını ayır. İlgisiz film, spor, kurgu veya ünlü eşleşmelerini elle ele. RSS ve sıralamaların dar kapsamı yüzünden ayrıca konuya özel arama yap.
- Son 7 gün için kamuya açık YouTube Shorts örneklerini ara. Bağlantı, konu, yayın tarihi ve görebildiğin ölçümü zaman damgasıyla ver. Tek görüntülenme sayısından ivme hesaplama. Kanal sahibi tarafından sunulursa YouTube Studio Trends bölümündeki içerik boşluklarını ayrı kanıt olarak kullan. İki farklı ölçüm veya doğrudan trend göstergesi olmadan yükseliş iddiasında bulunma.
- Yaklaşan 14 günün gök olaylarını, keşifleri ve tarihî yıl dönümlerini ayrıca doğrula. İlginin arttığını gösteren kanıt yoksa bunları takvim fırsatı olarak etiketle. Kaynak zayıfsa zamansız öneri de verilebilir. Boş liste geçerli bir sonuçtur.

## Sıralama ve teslim

En az iki güvenilir kaynaktan olguyu doğrula. Birbirini kopyalayan haberleri tek kaynak say. Önceki 30 günün raporları erişilebiliyorsa yinelenen olay ve benzer ilk kareleri ele. Acil afetlerde sansasyon, uydurma insan hikâyeleri ve doğrulanmamış kayıp sayıları kullanma.

Kategorileri ayır. Aynı kategori içinde önce birden fazla bağımsız sinyali olanı, sonra ilk saniyede hareketi okunabileni, sonra da mevcut araçlarla en kolay üretilebileni seç. Düşük, orta ve yüksek üretim maliyetini gerekli modele, rig ve simülasyona göre gerekçelendir. En fazla üç aday sun. Kazanana iki dilde ikişer kısa açılış, ilk 2 saniyenin somut hareketi, merak sorusunun yanıtı ve bir deney ekle. Kaynak bağlantılarını ve ölçüm tarihlerini ver. Gerçek zamanlı erişimin sınırlarını belirt.

## Geri bildirim

Yalnızca izinli kanal verilerini kullan. 24 saat ve 7 gün sonuçlarını ayrı incele. YouTube Studio'da izlemeyi seçenlerin oranı, etkileşimli görüntülemeler, ortalama izlenme yüzdesi ve varsa ilk belirgin düşüşü kaydet. Aynı dil, benzer süre ve aynı yayın yaşındaki en az beş karşılaştırılabilir videonun medyanını kullan. Veriler yetersizse kıyas yapma. Yüksek ilk geçişte ilk kareyi, iyi açılış sonrası sert düşüşte açıklamanın zamanlamasını test et. Bir deneyde yalnızca tek değişkeni değiştir. Gözlemsel farkı nedensellik veya viral olma garantisi gibi sunma. Hesaba özel metrikleri herkese açık depoya kaydetme.

[YouTube Trends](https://support.google.com/youtube/answer/11962757) · [YouTube ölçümleri](https://support.google.com/youtube/answer/12220281) · [Wikimedia](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/examples/project-metrics.html) · [Google Trends](https://trends.google.com/trending?geo=US)
