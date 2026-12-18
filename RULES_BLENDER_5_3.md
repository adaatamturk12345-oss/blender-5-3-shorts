# Blender çekim kuralları

- demo.py gibi templates dizinini modül arama yoluna ekle. setup_shorts_scene yeni sahne oluşturur ve aktif sahneyi değiştirir. clear_scene artık hata verir. Var olan projeyi kaydetme veya toplu veri silme. Her çekim için yeni süreç ve çıktı dizini kullan.
- 1080 × 1920, varsayılan 30 fps. 60 fps seçilirse sesi ve kare aralıklarını buna göre yeniden hesapla. Zamanı saniyeden kareye bir kez çevir. İlk kare 1.
- Motor adını scene_setup seçsin. Yeni sürümlerde slot ve channelbag kullan. Eski Blender için geri dönüş yalnızca camera_rigs içinde. Oluşturduğun anahtarları hedefle. Özel kamera kısıtlarını silme.
- Bir kamera için bir yol kullan. Yolda yakınlaşma için lens_pull, bağımsız kamera konumu için snap_zoom kullan. Yol üzerindeki engelleri hareket önizlemesinde denetle.
- Materyaller için materials ve advanced_materials, geometrik taslak için environment, ışık için lighting kullan. Ölçek metre. Işıkları duvarların içinde bırakma.
- character_animation.travel hazır yerinde yürüyüş klibinin kökünü taşır. Dönen adım çevrimi sayısına göre klibi zamanla. Ayak sabitliğini elle kontrol et. physics.projectile ilk temasta durur. Sıvı, iskelet ve çarpışma simülasyonunu bu yardımcılarla yapılmış sayma.
- quality_control.inspect_shot nesne merkezini denetler. Siluet, örtülme veya metin taşması için görüntüyü ayrıca incele. check_light düşük çözünürlüklü PNG içindir.
