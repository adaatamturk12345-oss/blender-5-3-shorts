# Blender Shorts Studio V2

Dikey tarih ve bilim çekimleri için Blender Python araçları ve yönetmen yönergeleri. SKILL.md ile başla. Klasörü birlikte tut. GitHub bağlantısı tek başına yerel kurulum yapmaz.

## Windows PowerShell ile deneme

Depo klasöründe çalıştır. Blender yolu farklıysa ilk satırı değiştir. Her komutta yeni çıktı klasörü kullan. FFmpeg ve FFprobe PATH içinde olmalı. Python 3 yalnızca son birleştirme için gerekli.

~~~powershell
$blender = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $blender -b --factory-startup --python-exit-code 1 -P demo.py -- test out-test
& $blender -b --factory-startup --python-exit-code 1 -P demo.py -- motion out-motion
python finish.py out-motion out-motion.mp4
& $blender -b --factory-startup --python-exit-code 1 -P demo.py -- preview out-preview
& $blender -b --factory-startup --python-exit-code 1 -P demo.py -- final out-final
python finish.py out-final out-final.mp4
~~~

Demo bir saniyelik metal bağlantı parçası hareketidir. İlk testte SHOT OK, parlaklık ve kadraj çıktısını incele. Ekranda görünen gürültü düşük örnek sayısından kaynaklanabilir.

| Profil | Piksel | Motor | Çıktı |
|---|---|---|---|
| test | 216 × 384 | Cycles CPU | Tek kare ve parlaklık ölçümü |
| motion | 216 × 384 | Cycles CPU | 30 kare |
| preview | 540 × 960 | EEVEE | 30 kare |
| final | 1080 × 1920 | EEVEE | 30 kare |

Varsayılan 30 fps. 60 fps için demo.py içinde fps=60 ile birlikte son kareyi 60 yap ve tüm hareket aralıklarını ölçekle. Birleştirmede --fps 60 kullan.

## Bellek ve render

Önce preview kullan. Başlangıçta 1K dokular ve yinelenen nesnelerde paylaşılan mesh tercih et. Fizik önbelleğini ayrı bütçele. Kullanılabilir VRAM ve disk alanını yerelde ölç. render_manager kareler için yaklaşık alan kontrolü yapar.

Cycles için setup_shorts_scene çağrısına engine="CYCLES" ekle. preview ve final mevcut etkin CUDA veya OptiX aygıtını kullanır, aksi durumda CPU seçilir. Kullanıcı tercihlerini değiştirmez. Fabrika ayarlarıyla GPU seçimin okunmayabilir. Konsoldaki aygıtı kontrol et. Denoise desteği bulunmayan derlemelerde configure sonrası scene.cycles.use_denoising = False ayarla.

## Ses ve altyazı

Farklı çekimlerin karelerini aynı çözünürlükte, tek klasörde shot_0001.png ile başlayan kesintisiz sıraya getir. İlgili klasöre zamanlanmış UTF-8 captions.srt koy. WAV dosyalarını çalışma dizininde hazırla. TTS, konuşma tanıma ve hazır karakter modelleri dahil değildir.

~~~powershell
python finish.py out-film film.mp4 --voice narration.wav --fx effects.wav --captions
~~~

Her seçenek isteğe bağlıdır. Efekt için anlatım gerekir. Altyazı için libass destekli FFmpeg gerekir. Ses görüntüden uzunsa önce zamanlamayı düzelt. MP4 mevcut bir dosyanın üzerine yazılmaz.

## Doğrulama

Blender 4.3.2 üzerinde CPU test ve motion ile eski sahne koruması, hedef kadrajı, hareket ve ışık kontrol edildi. FFmpeg ile kısa sentetik ses, efekt ve örnek SRT kullanıldı. Blender 5.3, GPU ve tam çözünürlüklü EEVEE için yerel doğrulama gerekir.
