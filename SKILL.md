---
name: blender-5-3-shorts
description: Build a 9:16 Blender science or history short from a topic, direct English narration, render, subtitle and verify the MP4.
---

# Konudan filme

1. Yalnızca konu verildiğinde varsayılan dil Amerikan İngilizcesi, biçim 9:16 ve anlatım enerjik olsun. Önce konuyu en az iki güvenilir kaynakla araştır. Tahminleri ve ölçüleri doğrula. Kullanıcıya kaynakları göster. Telifli görselleri veya birinin sesini kopyalama.
2. director.md, storytelling.md ve voice_direction.md dosyalarını oku. İki açılış fikrinden ilk karede hareketi en anlaşılır olanı seç. Konuya özel planı runs altında yeni bir JSON dosyasına yaz. examples/eclipse.json basit şema örneğidir. Örnek Boston sahnelerini yalnızca bu olaya uyuyorsa kullan. İzinli yerel varlık varsa model ve asset alanlarıyla assets içindeki GLB dosyasını seç. Karmaşık canlandırmalarda konuya özel ayrı Blender çekimleri tasarla ve önizlemeyi incele. Hazır olmayan model veya simülasyonu yapılmış sayma.
3. Windows'ta README içindeki ilk kurulum adımlarını kontrol et. Python 3.12, FFmpeg, FFprobe, Blender 5.3 ve proje sanal ortamını kullan. Yerel çalışmada ücretli topic.py gerekli değildir. Kullanıcı özellikle seçmedikçe yerel Kokoro kullan. Hesap anahtarı isteme, yazdırma veya kaydetme.
4. Önce python produce.py runs/plan.json --hook --profile draft çalıştır. İlk üç çekimi hem sesli hem sessiz değerlendir. Duraklama, vurgu, kelime sonu, ışık ve kadraj hatalarını düzelt. Aynı planı kullanarak python produce.py runs/plan.json --profile final ile tam sürümü üret. Üretim mümkünse yalnızca taslakla durma. Gerekirse önce preview ile ara kontrol yap.
5. Son MP4'ü izle ve dinle. Sesin son hecesi, efekt düzeyi, altyazı okunurluğu, kaynaklarla uyum ve kare sayısını kontrol et. Film, kaynaklar, yapay ses beyanı ve sınırlamaları teslim et. Çalıştırılamayan adımları belirt. Dışarıya yayınlama.

## Konu seçimi ve çekim denetimi

Konu belirtilmediyse veya trend araştırması istendiyse önce .agents/skills/shorts-trends/SKILL.md yönergelerini kullan. Kullanıcı belirli bir konu seçtiyse sırf daha popüler görünüyor diye değiştirme. Yalnız rapor istenirse üretime geçme. Çekim istendiğinde production-review.md ölçütlerini uygula.
