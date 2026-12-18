# Blender Shorts Studio

Codex ve Antigravity için aynı proje. Konuyu ajan araştırır, kaynaklı çekim planını JSON olarak yazar. Python her repliği seslendirir, süreyi ölçer ve Blender çekimlerini buna göre zamanlar. FFmpeg altyazıyı ve ses efektlerini ekler. Film kendiliğinden yayımlanmaz.

## Bir defalık Windows kurulumu

Blender 5.3, Python 3.12 ve PATH üzerinde libass ve libx264 destekli FFmpeg ile FFprobe gerekir. Bu depoyu bilgisayara çıkar ve kök klasörü çalışma alanı olarak aç. Model dosyaları yaklaşık 340 MB. İlk kurulum PyPI ve GitHub'a bağlanır. Model özetleri setup_voice.py içinde sabitlenmiştir. Betik sanal ortam kurar ve testleri çalıştırır.

~~~powershell
.\bootstrap.ps1
.\.venv\Scripts\python.exe produce.py examples/boston.json --hook --profile draft
~~~

Blender farklı dizindeyse BLENDER ortam değişkenine yürütülebilir dosyanın tam yolunu yaz. Komut yeni bir runs/film-* dizini oluşturur. Paylaşılabilir çıktılar film.mp4 ve credits.txt dosyalarıdır. job.json, ses, kareler ve captions.srt inceleme için saklanır. Eski çıktıların üzerine yazılmaz.

## Yalnız konu vererek kullanım

Depo kökünde çalışan Codex veya Antigravity oturumunda örneğin “Konu: Ay tutulmasında Ay neden kırmızı görünür? İngilizce bir 3D Shorts üret.” yaz. Ajan .agents/skills/blender-5-3-shorts/SKILL.md üzerinden kökteki yönergeleri izler. Otomatik algılama yoksa kökteki SKILL.md dosyasını açıkça belirt. Bir GitHub bağlantısı evdeki makineyi uzaktan çalıştırmaz. Bulut oturumunda yerel araç ve dosya erişimi ortama bağlıdır.

### Doğrudan terminal

~~~powershell
.\.venv\Scripts\python.exe produce.py examples/boston.json --audio-only
.\.venv\Scripts\python.exe produce.py examples/eclipse.json --profile preview
.\.venv\Scripts\python.exe produce.py examples/boston.json --profile final
~~~

Ajan olmadan serbest konudan otomatik planlama için isteğe bağlı ücretli komut aşağıdadır. OPENAI_API_KEY ve web aramasını destekleyen bir Responses modeli gerekir. SHORTS_PLANNER varsayılanı gpt-5-mini. İki API isteği ve web araması ücret doğurabilir. Çıktı basit geometrik çizimlerle sınırlıdır. Kaynakları ve iddiaları yayın öncesi denetle.

~~~powershell
.\.venv\Scripts\python.exe topic.py "Why does an eclipse happen?" --paid-planning
~~~

### Ses yönetimi

Varsayılan Kokoro am_michael. --voice am_puck gibi farklı bir ses seçilebilir. performance.py repliğin içinde perde ve enerji değiştirir. --hook ilk üç çekimi seçer. Her replik ayrı üretildiği için metni veya tonu değiştirerek yeni bir yorum alabilirsin. Yalnızca oturumda açıkça istenirse ücretli sağlayıcı kullan.

| Seçenek | Gereksinim | İşlev |
|---|---|---|
| --engine kokoro | Yerel model | İngilizce tempo, vurgu, duraklama |
| --engine openai | OPENAI_API_KEY | gpt-4o-mini-tts, cedar ve replik yönetimi |
| --engine eleven | ELEVENLABS_API_KEY ve ELEVENLABS_VOICE_ID | eleven_v3 duygu etiketleri ve karakter zamanları |

API seçenekleri replikleri ilgili sağlayıcıya gönderir. Anahtarları yalnızca yerel ortam değişkenlerinden al. Ücretli istekte hata olursa otomatik yeniden satın alma yapılmaz. Eleven zamanları eşleşmezse ve diğer motorlarda kelime uzunluğuna göre yaklaşık altyazı zamanlaması kullanılır. Yapay ses beyanını yayın açıklamasına ekle.

### 3D modeller

director.md içindeki design şeması JSON ile hareketli nesneler kurar. Yerel, güvenilir ve kullanma hakkın olan assets/motor.glb dosyası için çekimde "scene":"model","asset":"motor" kullan. Model kadraja ölçeklenir ve döner. Otomatik karakter rigleme yoktur. Boston sahneleri stilize anlatımdır. Dalga şekil anahtarlarıyla canlandırılır. Akışkan simülasyonu veya tarihsel ölçekte rekonstrüksiyon değildir.

| Profil | Görüntü | Motor |
|---|---|---|
| draft | 324 × 576, 15 fps | Cycles CPU, 2 örnek |
| preview | 540 × 960, 30 fps | EEVEE |
| final | 1080 × 1920, 30 fps | EEVEE |

Önizlemeyi kontrol etmeden pahalı bir render başlatma. Kareler için yer ayır. Örneğin 60 saniye 30 fps çekimde 1800 PNG gerekir. Bağlantılı kopya desteklenmezse iki kat alan gerekebilir. Blender --offline-mode ile başlatılır. Bu seçenek işletim sistemi düzeyinde ağ yalıtımı sağlamaz. ONNX telemetri seçeneği kapatılır. Model süreci render öncesi sonlandırılır.

## Doğrulama ve kapsam

- python -m unittest discover -s tests ile doğrulama, süre, altyazı, kaynak ve efekt testleri.
- Linux Blender 5.3.1 CPU üzerinde beş Boston sahnesi, GLB içe aktarma ve JSON geometrisi denendi. Yerel ses ve 3D kareler ayrı aşamalarda üretilip FFmpeg ile iki kısa açılış olarak birleştirildi.
- Birleşik denemede ortamın telemetri bağlantısı engellendi. Çevrimdışı Blender ve ayrı ses süreci ile Linux üzerinde examples/eclipse.json komutu 21 karelik sesli MP4 üretti. Windows uçtan uca testi, EEVEE/GPU, ücretli API'ler ve Antigravity'de otomatik keşif doğrulanmadı.
- demo.py eski teknik testtir. Blender -b --offline-mode --factory-startup --python-exit-code 1 -P demo.py -- test out-test komutuyla tek kare alınabilir.

[Ses motoru karşılaştırması ve kaynaklar](research.md)

## Konu tarama

Konu seçimi için [trend yönergelerini](.agents/skills/shorts-trends/SKILL.md) izle. Python 3.11 veya yenisiyle `python -B trends.py --geo US` komutu son beş günün İngilizce Wikipedia tablolarını ve ABD Google Trends akışını okur. Sonuçlar standart çıktıya yazılır. Ağ erişimi gerekir. Google ülke kodu değiştirilebilir. Wikipedia dili İngilizce kalır. Bu yardımcı kod kanal hesabına erişmez. YouTube örneklerini ajan ayrıca araştırır. Zamanlama sohbet otomasyonu üzerinden yapılır. Bu depoyu kopyalamak zamanlanmış görev oluşturmaz.
