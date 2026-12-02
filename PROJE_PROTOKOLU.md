# Selim Ergincan • DSA 210 proje protokolü

**Sürüm 4 · 2 Aralık 2026 · Sonuç sonrası güncel çalışma belgesi**

## Araştırma sorusu

2023’ün ilk yarısındaki Fenerbahçe A takımı maçlarında, Türkiye ve 12 il için eş zamanlı X/Twitter gündem listelerindeki maça özgü başlıkların şehir–ülke uyuşmazlığı maçtan önceki üç saat ile maç başlangıcından sonraki üç saatte nasıl değişiyor? İlk 10 sırayla bulunan sonuç, arşivde yayımlanan listenin tamamına bakınca ne kadar değişiyor?

Burada “görünürlük”, arşivdeki bir trend başlığının listede yer almasıdır. Tweet, kullanıcı, taraftar sayısı, takım desteği, oy verme davranışı veya nedensel etki ölçmüyoruz.

## 1. Yenilik iddiamız ve sınırı

Yenilik iddiasını 13 doğrudan veya yakın birincil çalışmayla karşılaştırdık. 2 Aralık 2026’da “local/national Twitter trends”, “city/country trending topics football/sports”, “geotagged football event detection” ve “spatial coverage of trending topics” kavramlarıyla hedefli web/literatür araması yaptık; yayınevi, DOI veya yazar arşivindeki birincil metinleri açıp yöntem ve veri kapsamını kontrol ettik. Bu sistematik bir veri tabanı taraması değildir; tüm veri tabanları, diller ve eşanlamlı terimler tüketilmedi. Bu nedenle tarama “ilk çalışma” iddiasını destekleyemez.

| Çalışma | Veri ve soru | Bizim konumuzla örtüşen taraf | Bu projeden ayrıldığı nokta |
|---|---|---|---|
| Najafi ve ark. (2024), [#Secim2023 veri makalesi](https://doi.org/10.1038/s41598-024-58006-w) | Türkiye ve 12 il için gündem verisi; gündemlerin zaman içindeki görünümü ve şehir/ülke benzerliği | Aynı arşiv ve yerel–ulusal trend karşılaştırması; bu nedenle genel şehir–ülke benzerliği bizim yeniliğimiz değildir | Biz sabit bir gerçek maç fikstürünü olay çıpası yapıyor, kaynaklı maç etiketlerinin görünürlüğünü eşlenmiş maç pencerelerinde ölçüyor ve ilk 10 ile arşivde dönen tüm girdileri aynı gözlemlerde kıyaslıyoruz |
| Ferrara, Varol, Menczer ve Flammini (2013), [Traveling Trends](https://doi.org/10.1145/2512938.2512956) | ABD’de 63 şehir ve ülke trend listelerinin 50 gün boyunca 10 dakikada bir izlenmesi; 11 binden fazla trendin şehirler ve ülke düzeyindeki yayılımı | Bu, yerel ve ulusal resmî trend listelerini, zaman damgalarını ve ilk 10 görünürlüğünü kullanan en yakın tasarım akrabalarımızdan biridir; genel şehir–ülke trend görünürlüğü veya yayılımı yeni değildir | Trendlerin şehirler arası ortaya çıkış/yayılım ağını inceler; Fenerbahçe fikstürüne göre önceden tanımlanmış tek maç etiketlerinin eşlenmiş maç önü–sonrası görünürlüğünü veya aynı kayıt çiftinde ilk 10/tüm arşiv listesini kıyaslamaz |
| Naaman, Becker ve Gravano (2011), [Hip and Trendy](https://doi.org/10.1002/asi.21489) | New York için resmî yerel trendler ve 48 milyondan fazla NYC kullanıcısı tweeti; trend türlerini ve bunların özelliklerini sınıflandırma | Yerel resmî trend başlıklarını inceler; futbol maçı ve yerel olay örnekleriyle olay/olay-dışı trend ayrımını ele alır | Tek bir şehirde trend türlerini ve ilişkili tweetleri karakterize eder; maç fikstüründen seçilmiş tek etiketi şehir–ülke listelerinde eşlenmiş maç önü/sonrası pencerelerde veya liste derinliklerinde karşılaştırmaz |
| Wijnants, Blazejczak, Quax ve Lamotte (2014), [TweetPos](https://doi.org/10.5220/0004943502570266) | Coğrafi etiketli futbol tweetlerinin saatlik dağılımı; Belçika millî takımının iki Dünya Kupası eleme maçı çevresinde RodeDuivels etiketinin coğrafi yayılımı | Futbol olayını ve maç etiketi taşıyan içeriğin zaman/coğrafya boyunca görünürlüğünü doğrudan inceler; olay çevresi futbol sosyal medya analizi yeni değildir | Tweet sayısı ve tweetlerin coğrafi kökenini ölçen bir görselleştirme aracıdır; resmî şehir/ülke trend listelerinde eşlenmiş maç önü/sonrası uyuşmazlık veya liste derinliği duyarlılığı ölçmez |
| Abdelhaq, Sengstock ve Gertz (2013), [EvenTweet](https://doi.org/10.14778/2536274.2536307) | Avrupa’dan coğrafi etiketli tweet akışı; Euro 2012 sırasında futbol maçlarının yerini ve başlangıç zamanını çevrimiçi saptama | Futbol maçını, zaman ve coğrafyayı Twitter verisinde birlikte ele alır; olay çevresinde konum-zaman analizi yeni değildir | Gerçek zamanlı olay saptama algoritmasıdır; resmî şehir/ülke trend listelerindeki sıralı başlıkları veya fikstürden seçilen etiketi eşlenmiş fazlarda ve liste derinliklerinde karşılaştırmaz |
| Patroumpas ve Loukadakis (2016), [Monitoring Spatial Coverage of Trending Topics in Twitter](https://doi.org/10.1145/2949689.2949716) | Coğrafi etiketli tweet akışlarında belirli bir konunun yerel hücrelerdeki kapsamının ve zaman içindeki genişleme/daralmasının gerçek zamanlı izlenmesi | Trend konularının mekânsal ve zamansal değişimini doğrudan ele alır; coğrafi kapsam değişimini incelemek tek başına yeni değildir | Tweet düzeyindeki mekânsal kapsam algoritmasını inceler; resmî şehir–ulusal listelerin sıralı girdilerini veya fikstürle önceden belirlenen maç pencerelerini karşılaştırmaz |
| Albishry, Crick, Fagade ve Tryfonas (2018), [Popularity and Geospatial Spread of Trends on Twitter](https://doi.org/10.1007/978-3-319-98443-8_16) | 2016–2017’de yedi Orta Doğu ülkesinde bir yıllık Twitter trend verisi; trendlerin yerler ve ülkeler arasındaki yayılımı | Bölgesel/national trend verisini ve coğrafi yayılımı inceler; Türkiye dışındaki yakın bağlamdır | Tek tek trend içeriğini çözümlemekten çok trend yayılım grafiğini ele alır; şehir–ülke eşlenmiş maç pencereleri ve maç-özgü görünürlük sonucu yoktur |
| Van Horn, Beveridge ve Morey (2016), [Attention Ecology](https://dhq-static.digitalhumanities.org/pdf/000271.pdf) | ABD’de dokuz şehir ve ülke listelerinde beş dakikada bir arşivlenen ilk 10 trend; trend dolaşımı ve coğrafi yayılım | Yerel ve ulusal trend listelerini birlikte incelemesi ve ilk 10 listesini kullanması yakın yöntemsel örnektir | Fikstür-temelli futbol olayı ve maç başına eşlenmiş görünürlük sorusu yoktur; ilk 10/tam arşiv listesi duyarlılığını bu Türkiye vaka tasarımıyla ele almaz |
| Öztürkcan ve ark. (2019), [Türkiye liglerinde futbol tweetleri](https://doi.org/10.1080/0144929X.2019.1583284) | 2013 ve 2018 Türk ligleri için gerçek zamanlı tweet akışları; maç öncesi, maç sırası ve sonrası tweet hacmi | Türk futbolu ve maç çevresindeki zaman pencereleri örtüşür | Tweet hacmi/ileti davranışı ölçer; şehir ve Türkiye gündem listelerindeki başlık sırası veya görünürlüğünü ölçmez |
| Lemoine-Rodríguez ve ark. (2026), [29 şehirde çevrimiçi söylem](https://doi.org/10.1016/j.cities.2026.107696) | Yılbaşı çevresindeki altı günde konum bilgili tweetlerden konu modellemesi | Belirli bir dönemde bir konunun şehirler arasında görünürlüğünü karşılaştırır | Biz her maçın başlama saatine göre eşlenen şehir ve ülke listelerinde aynı ifadenin ilk 10 sıraya girip girmediğini ölçüyoruz |
| Higham ve ark. (2014), [Anticipating Activity in Social Media Spikes](https://arxiv.org/abs/1406.2017) | İngiltere Premier Ligi teknik direktör haberi ve Bundesliga maçı çevresinde Twitter etkinliği; ağ yapısıyla etkinlik sıçramalarını modelleme | Futbol olayı çevresinde Twitter verisini ve zamansal etkinlik değişimini inceler; konuya en yakın olay-temelli çalışmalardan biridir | Kullanıcı/tweet etkinliğini tahmin eder; Türkiye ile şehirlerin trend listelerindeki etiket görünürlüğünü veya liste derinliğini eşleştirmez |
| Akpınar (2022), [derbi hashtag analizi](https://doi.org/10.52693/jsas.1214612) | Galatasaray–Beşiktaş derbisi için `#GSvBJK` etiketli 49.258 tweet; hashtag, emoji ve n-gram analizi | Maça özgü etiketin kullanımı ve Türk futbolu doğrudan örtüşür | Tek maçın tweet içeriklerini inceler; eşlenmiş şehir–ülke trend listesi veya liste derinliği karşılaştırması yapmaz |
| Tabuk ve Karadağ (2022), [dört kulübün kurumsal Twitter hesapları](https://doi.org/10.30769/usbd.1211775) | Dört büyük kulübün 1 Ağustos 2019–10 Ağustos 2020 tarihli resmî gönderileri; hashtag ve içerik kullanımı | Türk kulüplerinin hashtag pratikleri ile futbol/diğer branş ayrımı için bağlam sağlar | Kulüplerin yayımladığı gönderileri inceler; kullanıcıların şehir/ülke trend listelerini incelemez |

Bu karşılaştırmadan çıkan **sınırlı ve savunulabilir katkı** şudur: gerçek fikstürden tüm uygun maçları önceden belirlemek (etiket görünmese de maçı paydada tutmak); Türkiye ve il listelerini aynı 30 dakikalık aralık içinde zaman bakımından eşlemek; her maç için maç-özgü, kaynaklandırılmış etiket görünürlüğünü maç öncesi ve maç başlangıcından sonraki sabit pencerelerde karşılaştırmak; ilk 10 ile arşivde dönen bütün girdileri aynı eşlenmiş kayıtlarda duyarlılık analizi olarak kıyaslamak; önce illeri, sonra maçları eşit ağırlıklandırmak. Bu katkı genel yerel–ulusal trend karşılaştırması, trend türü sınıflandırması veya futbol çevresindeki coğrafi tweet analizinin kendisi değildir. Hip and Trendy yerel trend türlerini; TweetPos maç etiketli tweetlerin coğrafi değişimini; EvenTweet Euro 2012 maçlarının tweet akışında konumunu ve başlangıç zamanını; Patroumpas ve Loukadakis ise trend konuların coğrafi etiketli tweetlerdeki mekânsal kapsamını inceler. Biz resmî şehir/ülke trend listelerindeki maça özgü etiketi fikstüre göre eşlenmiş iki fazda karşılaştırıyoruz. Hedefli tarama “ilk çalışma” iddiasını kanıtlamaz; son metinde “ilk” denmeyecek.

Bu yakın çalışmaların ölçü birimi trend sınıflandırması veya coğrafi tweet akışıdır. Biz tweet metni/konumu ya da trend türünü değil, kaynaklı maç etiketinin resmî sıralı şehir–Türkiye listelerinde eşlenmiş zaman pencereleri ve liste derinliklerindeki uyuşmazlığını ölçüyoruz.

Fenerbahçe vakası Selim’in ilgisiyle kişisel anlam taşır; tek başına yöntemsel yenilik değildir. Selim’in uzun futbol geçmişi, otomatik sonuçları veya faz/şehir bilgisini görmeden, bir başlığın ilgili maçı mı, başka branşı/olayı mı anlattığını gerekçeli biçimde değerlendireceği kör etiket denetimine katkı sağlar. Bu deneyim bir veri kaynağı veya bağımsız uzman doğrulaması gibi sunulmayacaktır. Bu, projenin kişisel çerçevesidir; Selim’in kişisel veri kümesi kullandığı anlamına gelmez.

## 2. Veri ve çalışma kapsamı

Ana kaynak Sabancı Viral Lab’ın Harvard Dataverse’te yayımladığı #Seçim2023 gündem arşivinin 8. sürümüdür. Katalogda Türkiye ve 12 il için Ocak–Haziran 2023 arasında 78 aylık dosya vardır. `data/dataverse_manifest.csv` dosya kimliklerini, boyutları ve katalog MD5 değerlerini saklar; ham arşivler `data/raw/` dizinindedir. Tüm 78 yerel dosyanın boyutu ve MD5 değeri katalogla karşılaştırıldı; yerel dosya kümesinde eksik veya fazladan dosya bulunmadı. Sıkıştırılmış dosyaların tamamı açılabilir. [Veri kümesi ve sürüm kaydı](https://doi.org/10.7910/DVN/QJA1ZW)

| Arşiv bölgesi | Yerel dosya etiketi |
|---|---|
| Türkiye | `Turkey` |
| Adana, Ankara, Antalya, Bursa | `Adana`, `Ankara`, `Antalya`, `Bursa` |
| Diyarbakır, Eskişehir, Gaziantep, İstanbul | `Diyarbakır`, `Eskişehir`, `Gaziantep`, `Istanbul` |
| İzmir, Kayseri, Konya, Mersin | `Izmir`, `Kayseri`, `Konya`, `Mersin` |

Fikstür defteri `data/fixtures_2023_h1.csv` 28 aday karşılaşma içerir. Bunun 26’sı sahada oynanmış resmî A takım maçıdır: 19 Süper Lig, 5 Türkiye Kupası ve 2 UEFA Avrupa Ligi. İki hükmen sonuçlanan lig maçı oynanmadığı için maç günü gündemi olarak analize girmez. Her satırın resmî maç kartı veya UEFA karşılaşma kaynağı bulunur.

**Mayıs ayrımı:** 3, 7, 18, 24 ve 30 Mayıs’ta oynanan beş maç, dört ildeki keşif pilotunda zaten kullanıldı. Etiket ve zaman eşleme kuralları bu pilot sırasında geliştirildi. Bu beş maçı ana hipotez sınamasına katmak, kuralı gördüğümüz veride sınamak olur. Bu nedenle ana, doğrulayıcı örneklem Ocak–Nisan ve Haziran’daki 21 oynanmış maçtır. Mayıs pilotu ayrı gösterilir; ana sonuçlarla birleştirilmez. Mayıs’ın diğer sekiz il dosyası sırf kapsamı büyütmek için doğrulayıcı analize eklenmez.

**Veri kaynağına uygunluk:** Resmî proje yönergesi yalnızca iki veri kaynağı sınıfına izin verir: öğrencinin kendisine ait kişisel verisi veya ders laboratuvarının sağladığı #Seçim2023 araştırma verisi. #Seçim2023, diğer çevrimiçi kaynaklarla birleştirilebilir. Bu çalışma ikinci seçeneği kullanır: arşivlenmiş trend listeleri ana veri; resmî fikstür ve etiket kaynakları çevrimiçi yardımcı kaynaklardır. Kişisel YouTube/Spotify geçmişi zorunlu değildir. Başkasına ait kişisel geçmiş, Selim’in kişisel verisi olarak sunulamaz.

## 3. Sabit analiz birimleri ve hipotez

- **Olay:** resmî fikstürdeki tek bir Fenerbahçe A takım maçı.
- **Eşlenmiş gözlem:** maç öncesi ve maç başlangıcından sonraki üçer saatlik pencerelerin her birinde altı adet 30 dakikalık aralıktan biri, Türkiye listesi ve 12 il listesinden biri.
- **Görünme:** önceden kaynaklandırılmış o maça özgü başlık veya etiketin ilgili listede bulunması. Aynı listede iki eşanlamlı yazım bulunması tek görünmedir.
- **Birincil sonuç:** geçerli aralıklarda Türkiye ve bir ilin ilk 10 listesinin maça özgü görünürlük bakımından farklı olduğu aralıkların oranı.

Her aralık şu dört hücreden tam birine girer: ikisinde de var, yalnız şehirde var, yalnız Türkiye’de var, ikisinde de yok. “İkisi de yok” gözlenmiş sıfırdır; eksik aralık değildir. Yönlü iki uyuşmazlık hücresi ayrıca raporlanır.

**Birincil H0:** ilk 10 listelerindeki maç başına Türkiye–şehir uyuşmazlık oranı, maç öncesi ve maç başlangıcından sonraki üç saat arasında sistematik olarak değişmez. **Birincil H1:** eşlenmiş maçlardaki faz farkı sistematik olarak sıfırdan farklıdır; yön iki taraflıdır. Arşivdeki tam listenin ilk 10’a göre farkı ikincil sıra-derinliği analizidir. Birincil betimleme iki fazdaki oranları, aralarındaki yüzde puan farkını ve kapsama sayılarını gösterir; tek bir p-değeriyle sonuç verilmeyecek.

## 4. Maça özgü etiket sözlüğü

Etiket sözlüğü ana arşivdeki trend adları açılmadan oluşturulup tarihlenir. Her satırda ifade, normalleştirilmiş biçim, etiket türü, kaynak URL’si, kaynağın/duyurunun tarihi, kaynak türü, gerekçe ve durum tutulur.

1. Birincil etiket için önce tarihli, maça özgü bir hashtag aranır. Resmî kulüp, organizasyon veya yayıncı hesabının paylaşımı; bu paylaşımı ve tarihini açıkça aktaran doğrulanabilir maç haberiyle desteklenebilir.
2. Bir maç için böyle bir hashtag bulunamazsa, tahminî kısaltma üretmek yerine fikstür CSV’sindeki resmî ev sahibi ve deplasman adlarından sabit biçimde `ev sahibi - deplasman` kanonik eşleşme adı oluşturulur. Bu satır `canonical_fixture_pair` türüyle işaretlenir; TFF/UEFA fikstür kartı kaynak gösterilir.
3. Her maç için yalnızca birincil sözlük etiketi kullanılır. `label_type` alanı `official_match_hashtag` veya `canonical_fixture_pair` olur. Ana tahmin bu önceden belirlenmiş hiyerarşiyle bütün uygun maçları kapsar; etiket türüne göre ayrı özet ve kanonik yedekli maçları dışarıda bırakan duyarlılık analizi de raporlanır. Sekizden az maç içeren tür grupları çıkarımsal değil betimleyici sonuç olarak sunulur; sekiz ve üstü grup özeti de ikincil/keşifsel karşılaştırmadır, birincil hipotezin yerine geçmez.
4. İki takımın maç eşleşmesine özgü kısaltmaları ancak tarihli, doğrulanabilir bir kaynakla bu maça bağlandığında kabul edilir. Sözlükte kaynağı bulunmayan varyant, sonuçta görüldükten sonra eklenmez.
5. Tek başına `Fenerbahçe`, tek takım kısaltması, oyuncu adı, genel tezahürat ve tekrar eden genel maç günü etiketi yeterli kanıt değildir. Bir etiketin futbol yerine basketbol/voleybol gibi başka branşı anlatma ihtimali varsa “belirsiz” sınıfında kalır.
6. Unicode normalleştirme, Türkçe `I/İ/ı/i`, büyük-küçük harf, boşluk, noktalama, `#` ve ayraç eşlemesi açıkça tanımlanır. Yazım birleştirmeleri, kelime/etiket sınırlarını korur; gelişigüzel alt dize eşleşmesi yapılmaz.
7. Selim, otomatik sınıflandırma ve ulusal/şehir sonucu gösterilmeden, farklı maçlardan isabet ve isabet olmayan örnekleri “bu maç”, “başka olay/branş” veya “belirsiz” diye gerekçelendirir. Örnekleme tohumu ve seçilme olasılığı saklanır. Bu denetim tüm sözlüğü hatasız ilan etmek için değil, hata türlerini ve yanlış sınıflandırma riskini görünür kılmak içindir.

Yönerge projenin farklılaşmasını (creativity) bekler; kişisel veri kullanmayı şart koşmaz. Bizim veri kaynağı seçimi açıkça izin verilen #Seçim2023 arşividir. Kişiselleştirme, Selim’in Fenerbahçe futbol bağlamını seçmesi ve etiketlerin bağlamını gerekçeli biçimde incelemesidir. Bu kişisel çerçeveyi yöntemsel yenilik iddiasıyla karıştırmayacağız. Yönerge #Seçim2023 veri kümesini başka çevrimiçi kaynaklarla birleştirmeye izin verir; hashtag dışında tek bir zorunlu etiket biçimi koymaz. Bu yüzden TFF/UEFA fikstür adını iki kaynaklanmış yedek etiket olarak kullanmak ders kuralı açısından ek onay gerektirmiyor; yöntemsel riskini `label_type` ile açıkça ayırıp hashtag bulunan maçlardaki duyarlılık sonucuyla göstereceğiz. Bu nokta için hocaya e-posta atmak gerekmiyor. Yine de sözlü teyit istenirse ders/ofis saatinde sorulabilir; 24 Kasım duyurusu proje önerileri için e-posta göndermemeyi söylüyor.

Ana sözlük hazırlanırken Mayıs pilotu yöntem geliştirme amacıyla kullanılabilir. Ocak–Nisan ve Haziran ana sonuçları, sözlük ve analiz kuralı dondurulana kadar açılmaz. Sözlükte sonradan hata bulunursa önceki sürüm saklanır; düzeltme tarihi, nedeni ve ana sonuca etkisi raporlanır.

**30 Kasım kural kalibrasyonu:** Selim, 18 Mayıs Fenerbahçe–Trabzonspor maçına göre `#FenerinMaçıVar` ifadesini genel/belirsiz (C), `#FBvTS` ifadesini bu maça özgü (A), `Sivasspor - Fenerbahçe` ifadesini genel/belirsiz (C) olarak sınıflandırdı. Pilot fikstür tablosu son ifadeyi 3 Mayıs Sivasspor–Fenerbahçe maçının kanonik adı olarak kaydediyor; tanımlı kategoriler içinde bu nedenle “başka maç” (B) olur. Bu mini çalışma trend arşivinden çekilmiş gözlemleri içermediğinden arşiv etiketi denetimi sayılmadı. 2 Aralık tarihli ayrı pilot örnek incelemesi ve sınırları bölüm 11’de kaydedilmiştir.

## 5. Eşleme ve sayım algoritması

1. Fikstürdeki başlama anını saat dilimi bilgisiyle oku; arşiv `as_of` zamanlarını UTC’ye çevir. Sunumda TSİ göster.
2. Her maç için iki pencere oluştur: maç öncesi `[başlama − 3 saat, başlama)` ve maç başlangıcından sonraki `[başlama, başlama + 3 saat)`. Her pencereyi kendi başlangıcından itibaren altı eşit, örtüşmeyen 30 dakika aralığa böl. Başlama anı ikinci pencereye dahildir; her pencerenin son sınırı hariçtir.
3. Her aralıkta önce orta noktaya zaman bakımından en yakın Türkiye kaydını seç. Eşitlikte erken kayıt kazanır. Ardından her il için aynı aralıkta bu Türkiye kaydına en yakın il kaydını seç; eşitlikte erken kayıt kazanır. Şehirler aynı Türkiye kaydıyla karşılaştırılır.
4. En yakın kayıt seçimini liste içeriğine bakmadan yap. İki kayıttan biri yoksa, zaman farkı 10 dakikayı aşıyorsa veya seçilen iki listeden biri 10 başlıktan kısaysa aralık ilk-10 analizinde geçersizdir. Dışlama nedenini ve dakika farkını sakla. 10 dakika ana toleranstır.
5. Aynı bölge ve `as_of` için tamamen aynı yinelenen satırları tekilleştirip say. Aynı bölge/zamanda içerik çelişiyorsa bu zaman damgasını kullanma; sessizce birini seçme.
6. Seçilen iki listede doğrulanmış maç sözlüğünü ara. İlk 10 ve aynı gözlemlerin arşivde dönen bütün başlıkları üzerinde ayrı görünürlük bayrağı oluştur. Ham sıralamayı veya tweet hacmini yeniden hesaplama.
7. Her maç–il–faz için altı aralığın dört hücre toplamı geçerli aralık sayısıdır. Uyuşmazlık oranı `(yalnız şehir + yalnız Türkiye) / geçerli aralık`; iki yönün oranı aynı paydayla ayrı verilir. En az bir tarafta görünür olan aralıklardaki koşullu uyuşmazlık oranı, paydayı ve tanımsız durumunu belirterek ikincil olarak verilir.
8. Bir maç–il–faz özeti için en az 4/6 geçerli aralık gerekir. Bir maçın birincil faz karşılaştırmasına girmesi için aynı en az 8/12 ilin hem öncesi hem sonrası bu koşulu karşılamalıdır. Her il için iki fazın oran farkını hesapla. Önce eşleşen illeri eşit ağırlıkla ortala, sonra uygun maçları eşit ağırlıkla ortala. Tüm 12 ili, her fazın kapsamasını ve iki fazda eşleşen il sayısını tabloda göster. Eşikler sonuçlara bakılmadan belirlenir.

## 6. İstatistik, belirsizlik ve sağlamlık

- Ana grafik her uygun maç için ilk-10 uyuşmazlık oranını maç öncesi ve maç başlangıcından sonraki iki fazda bağlar. Tam liste için aynı eşlenmiş gözlemlerle ikinci panel eklenir; yalnız şehir/yalnız Türkiye yönleri ve kapsama sayıları da gösterilir.
- Birincil faz karşılaştırması yalnız ilk-10 listelerinde yapılır. Belirsizlik aralığı maçları küme olarak yeniden örnekleyen sabit tohumlu bootstrap ile tahmin edilir; zaman aralıklarını veya illeri bağımsız maç gibi sayma. Sıfır olmayan maç faz farklarının yönü için iki taraflı tam işaret testi yardımcı ölçüdür. Teste giren maç ve sıfır fark sayısı raporlanır. Az maç varsa çözünürlük ve gücün sınırlı olduğu açıkça yazılır.
- Sıra derinliği analizinde ilk 10 ile tam yayımlanan liste aynı eşlenmiş kayıt çiftlerinde karşılaştırılır; her iki listede de en az 10 başlık bulunması gerekir. Böylece tam liste ölçümü, ilk-10 analizinden daha kısa listeleri ekleyerek paydasını değiştirmez. Ek derinlik duyarlılığında ilk 5/10/20, iki listenin de en az 20 başlığa ulaştığı ortak gözlem altkümesinde hesaplanır. Her derinlik ve faz için payda ayrıca yazılır.
- Önceden belirlenmiş sağlamlık kontrolleri: zaman toleransı 5/10/15 dakika; derinlik 5/10/20/tam liste ve her biri için ortak gözlem altkümesi; uygun il eşiği 6/8/10; her maçı sırayla dışarıda bırakma; maç öncesi ve sonrası fazları ayrı gösterme; Mayıs pilotunu ana analizden ayrı tutma. Bu karşılaştırmalar yeni birincil sonuç seçmek için kullanılmaz.
- Aynı gün ve maç penceresindeki başka önemli spor olayları resmî takvimden işaretlenir; gözlemlenmiş sonuçlara bakarak maç çıkarılmaz. Seçim ve kayıt zamanlamasında yalnız arşivin `as_of` alanı kullanılır. `created_at` alanı kaynak belgesiyle anlamı doğrulanmadan analizde kullanılmaz veya trend başlangıcı, veri yaşı ya da taraftar davranışı olarak yorumlanmaz.

## 7. Veri kalitesi ve kabul kontrolleri

1. Manifestte 78 benzersiz dosya vardır: 13 bölge × 6 ay. `analysis/download_data.py` Dataverse dosya kimlikleriyle arşivleri indirir; her dosyayı geçici ada yazar ve katalog bayt/MD5 doğrulaması başarılı olmadan hedef dosyanın üzerine taşımaz. Ardından `analysis/verify_data.py` dosya adını, bayt sayısını, MD5’i ve gzip akışını kontrol eder. 30 Kasım kontrolü: **78/78 sağlam; eksik, fazla veya katalog sağlama toplamı uyuşmayan dosya yok.**
2. Başlık adlarını okumadan, yalnızca fikstür saatleri, arşiv zaman damgaları ve liste uzunluklarıyla yapılan ilk kapsama denetiminde 21 ana maçın her biri 12 ilde de hem maç öncesi hem maç başlangıcından sonraki fazda 4/6 eşiğini aşar. 1.512 olası il–aralık çiftinin maç öncesinde 1.447’si, sonrasında 1.456’sı ana 10 dakika ve 10 başlık koşulunu sağlar. Bu metadata sonucu ana betikte yeniden üretildi; ham arşiv eşleşmeleri ve ana sonuçlar bölüm 11’de kaydedilmiştir.
3. Fikstür CSV’si 28 satırdır: 26 `played`, 2 `not_played_awarded`. Oynanmamış karşılaşmalar eşleme penceresi alamaz. Maç saati ve kaynak alanları boş olmamalıdır.
4. Her aralık en çok bir ülke kaydı ve bir il kaydı kullanır; en çok 6 aralık vardır. Her seçilmiş çift aynı aralıktadır ve ana tolerans içindedir.
5. Dört hücre toplamı geçerli aralığa eşittir; eksik aralık “ikisinde de yok” sayılmaz. Bir listedeki ilk-10 eşleşmesi aynı listenin tam listesinde de bulunur.
6. Birim örnekleri yarım saat sınırı, eşit uzaklıkta erken kayıt, kısa liste, boş liste, çelişkili tekrar, zaman farkı eşiği, Türkçe karakterler, birden çok eşanlamlı etiket, belirsiz branş, “ikisinde de yok” ve sıfır koşullu payda durumlarını kapsar.
7. Mayıs pilotundaki 111/120 eşlenmiş aralık çıktısı yeniden üretilir. Ana analizden en az bir maç satırı ham JSONL satırlarına dönerek bağımsız elle hesaplanır. Temiz bir kopyada tüm tablolar ve grafikler aynı komutla yeniden üretilir.

## 8. Yenilik ve yorum için durdurma koşulları

13 çalışmalık hedefli karşılaştırma kaynak veri makalesini, şehir–ülke trend listelerini, yerel trend türlerini, spor olayı tespitini ve futbol çevresindeki tweetleri, Twitter trendlerinin mekânsal kapsamını, maça özgü hashtag kullanımını ve şehirler arası konu yayılımını içerir. En yakın resmî liste çalışması *Traveling Trends*, şehir ve ülke trendlerini coğrafi yayılım yönünden karşılaştırır. *Hip and Trendy* yerel trendleri olay/olay-dışı türlerine ayırır; *EvenTweet* Euro 2012 maçlarını coğrafi etiketli tweet akışında saptar; *TweetPos* iki Belçika millî takımı eleme maçındaki hashtagli tweetlerin saatlik coğrafyasını inceler. Patroumpas ve Loukadakis genel trend konularının coğrafi etiketli tweetlerdeki kapsama değişimini modeller. Bu nedenle katkı, yerel–ulusal trend karşılaştırmasını veya futbol çevresi tweet analizini ilk kez yapmak değildir. Aday yenilik, bu arşivde fikstürden önceden belirlenen maç etiketlerini aynı yarım saatlik şehir–Türkiye trend çifti üzerinde, maç öncesi ve sonrası, ilk 10 ve tam liste derinliklerinde ölçen dar tasarımdır. Bu, savunulabilir bir aday yenilik çerçevesidir; hedefli literatür taramasına dayanır, tam sistematik tarama değildir ve yüksek not garantisi vermez. Bu 13 çalışmalık taramada tasarımın tüm bileşenlerinin aynısını bulmadık; bu “ilk çalışma” kanıtı değildir. Daha yakın bir örnek bulunursa yenilik cümlesi yeniden daraltılır.

Şu durumlardan biri çıkarsa yüksek puan vaadi veya sonuç iddiası kurulmaz: etiketlerin birden çok branşla sistematik karışması; ana eşlemelerin çok az maç bırakması; bir maç çıkarılınca ana farkın yön değiştirmesi; kaynak literatürde aynı event-level sorunun bulunması. Etkiyi ve sınırı raporlayıp yöntem alternatifini Selim’le değerlendireceğiz. Kaynak ve yönergede çözülmeyen ders kapsamı sorusu kalırsa hocaya e-posta atmak yerine ders/ofis saatinde sorulur; hocanın duyurusu proje önerisi için e-posta göndermemeyi söylüyor.

## 9. Teslim ürünü, AI ve öğrencinin rolü

Proje sonunda GitHub deposu teslim edilir. Ders yönergesi sunum boyutunu puanlama ölçütlerinden biri sayıyor ve sunum materyallerinin depoda kolayca incelenebilir olmasını istiyor; README, slayt, etkileşimli site ve kayıtlı video seçeneklerini açıkça kabul ediyor. Yönergede sınıfta sözlü sunum zorunluluğu belirtilmiyor. Biz araştırma sorusu, kısa yanıt, ana grafik, yöntem, kaynaklar, sınırlamalar ve yeniden çalıştırmayı tek, okunabilir İngilizce README’de sunacağız; README yönergede kabul edilen biçimlerden biridir. Ham arşiv yeniden dağıtılmayacak. Depo değerlendirme başında public olmalı, depo adı teslimden sonra değişmemeli. Düzenli, gerçek ilerlemeyi gösteren Git commit geçmişi korunmalı. [Proje yönergesi](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf) · [Ders duyurusu, 24 Kasım](https://sucourse.sabanciuniv.edu/plus/mod/forum/discuss.php?d=95161)

AI, kodlama, yöntem seçenekleri, literatür keşfi ve taslak metin üretimine yardım eder. Kaynak doğrulaması, her etiketin gerekçesi, Python çıktısı ve sayıların tablolarla tutarlılığı denetlenir. Selim nihai yorumları anlayıp onaylar ve çalışmanın sorumluluğunu taşır. Üniversitenin GenAI kılavuzuna göre kullanılan araçların katkısı çıktı içinde açıklanır. [Öğrenci GenAI kılavuzu](https://apps.sabanciuniv.edu/courses/syllabus/files/GenAIGuidelinesForStudents.html?term=202601&sc=DSA&cn=210&section=A&inline=1)

Ders yönergesi akran değerlendirmesine katılımı da notlandırma kapsamına alıyor. GitHub projesini 20 Aralık’ta bitirme hedefi bu ayrı ders-platformu adımını kaldırmıyor; SUCourse’ta açılacak değerlendirmeleri duyurulan aralıkta tamamlamak gerekiyor.

Selim’den beklenen esas katılım: sözlükteki branş/maç belirsizliğini örneklerle gerekçelendirmek; etiket denetimi örneklerini kör biçimde sınıflandırmak; ana grafikteki bir maç hesabını kontrol etmek; finalde bulguyu ve sınırlarını kendi cümleleriyle açıklayabilmek. Bunlar için tahmin edilen öğrenci süresi 1,5–2,5 saattir; gerçek ihtiyaç değişirse yeniden planlanır.

## 10. Başlangıç takvimi ve çalışma tahmini

İç hedef teslim edilebilir sürüm: **20 Aralık 2026**. Resmî duyuruda proje tarihi 10 Ocak 2027 olarak verilmiş; duyuruda kesin saat yok. 30 Kasım’daki GitHub URL formu ayrı idari adımdır; çalışma kodu ve fikir teslimi değildir. Bu plan 20 Aralık’a kadar yaklaşık **48–65 saat etkin proje emeği** öngörür. Bu, kalite veya nota dair garanti değildir.

| Dönem | Çıktı / tamamlanma ölçütü | Tahmin |
|---|---|---:|
| 30 Kasım–2 Aralık | Depo erişimi, yönerge kontrolü, yenilik/literatür karşılaştırması, veri doğrulama raporu, yöntem sürümü | 6–9 saat |
| 3–6 Aralık | 21 ana maç için kaynaklı etiket sözlüğü ve branş denetimi planı; fikstür çapraz kontrolü | 9–12 saat |
| 7–10 Aralık | Python JSONL okuma, eşleme, dört hücreler, kapsam çıktısı, birim ve kabul testleri | 10–14 saat |
| 11–13 Aralık | Dondurulmuş kural ile ana örneklem çıktıları; bağımsız ham kayıt hesabı | 6–8 saat |
| 14–16 Aralık | Sağlamlık analizi, maç kümeli belirsizlik, hata incelemesi ve bulgu cümlesi | 7–9 saat |
| 17–18 Aralık | README, yöntem ekleri, kaynaklar ve grafik; kör örnek denetimini kapatma | 5–7 saat |
| 19–20 Aralık | Temiz ortamda tekrar çalıştırma, depo/public erişim ve teslim kontrolü | 5–6 saat |

Luna ile kaynak taraması, kodlama, veri kontrolleri ve taslakları sürdüreceğiz. Ana hipotezin veya sınıflandırma/örneklem kararının değişmesi gibi yüksek etkili karar öncesinde, Luna’nın yeterliliği sınırlı görünürse model yükseltmenin nedenini sana önceden söyleyeceğim; rutin adımlarda model değiştirmeyeceğiz. Model değişse de kaynak ve hesap doğrulamasının yerini tutmaz.

## 11. Güncel durum ve bulgular

### Dondurulmuş yöntem ve ana hesap

Ana sonuç ilk kez 2 Aralık 2026 tarihinde, sözlükteki 21 birincil etiket ve 21 ana maçla hesaplandı. Sonuç görülmeden önceki protokol, etiket sözlüğü, fikstür tablosu ve analiz kodunun SHA-256 parmak izleri outputs/pre_analysis_versions.json dosyasındadır. Özgün protokol ve analiz betiğinin bayt düzeyinde kopyaları outputs/protocol_pre_analysis.md ve outputs/run_analysis_pre_analysis.py dosyalarında korunur.

Birincil ölçüm, eşleşmiş ilk-10 listelerinde maç etiketinin yalnızca şehir veya yalnızca Türkiye listesinde bulunduğu geçerli yarım saat aralıklarının oranıdır. Her maç–şehir grubunda geçerli aralıklar önce ortalanır, sonra şehirler ve maçlar eşit ağırlık alır. 21 maçın her biri 12 ilin tamamında kapsam eşiğini geçti. Analiz her fazda 252 maç–il özetini, maç öncesinde 1.447 ve maç başlangıcından sonra 1.456 geçerli il–zaman eşleşmesini içerdi.

İlk 10 listesinde eşit ağırlıklı uyuşmazlık ortalaması maçtan önce yüzde 3,37, başlangıçtan sonraki üç saatte yüzde 6,77 oldu. Önceden tanımlanmış ana fark +3,39 yüzde puanıdır. Maçları küme olarak 10.000 kez yeniden örnekleyen yüzde 95 yüzdelik aralığı −0,77 ile +8,06 puandır. On üç maçın farkı pozitif, dördünün negatif, dördünün sıfırdır. Sıfır olmayan 17 maç üzerindeki yardımcı iki taraflı kesin işaret testi p=0,049 verir. Bu test yönlerin dengesini ölçer; ortalama farkın sıfırdan farklı olduğuna dair kanıt olarak yorumlanmamalıdır. Bootstrap aralığı sıfırı içerir.

İlk 10 ile tam liste aynı geçerli kayıt eşleşmelerinde karşılaştırıldı. Tam liste için maç önü ortalaması yüzde 6,87, maç başlangıcı sonrası ortalaması yüzde 3,60 ve faz farkı −3,27 puandır. İlk 5, ilk 10, ilk 20 ve tam liste duyarlılıkları, iki kaynak listede de en az 20 girdi bulunan ortak eşleşmelerde sırasıyla +4,03, +3,39, +2,83 ve −3,27 puanlık değişim verdi. Sonuç sıra derinliğine duyarlıdır. Genel görünürlük arttı ifadesi kullanılmaz. İlk-10 bulgusu tam listeyle bulunan ters yönle birlikte raporlanır.

İlk-10 havuz sayımları maç öncesinde sırasıyla ikisi birden 221, yalnız şehir 2, yalnız Türkiye 48 ve ikisi de yok 1.176; maç başlangıcı sonrasında 1.022, 0, 100 ve 334'tür. Bu havuz sayımları tek başına eşit ağırlıklı ana ortalamayı vermez. Aynı Türkiye anlık kaydı birden çok şehir eşleşmesinde yeniden kullanılabilir.

### Sağlamlık, bağlam ve doğrulama

Resmî erkekler EuroLeague 2022–23 sezon fikstürü, ana örneklemdeki üç maç tarihi için futbol penceresine yakın bir Fenerbahçe Beko başlama saati buldu. 19 Ocak'ta Fenerbahçe–Monaco maçı futbol başlama saatinden 15 dakika sonra, 16 Mart'ta Valencia maçı 105 dakika sonra ve 6 Nisan'da Anadolu Efes maçı 15 dakika sonra başladı. Bu üç futbol maçı örneklemde tutuldu. Bu tarama diğer basketbol veya voleybol liglerini, aynı anda oynanan karşılaşmaları ya da diğer gündem konularını kapsamaz. Olay çakışmaları nedeniyle nedensel çıkarım yapılmaz.

Her maç sırayla çıkarıldığında ilk-10 faz farkı +1,83 ile +4,53 puan arasında kaldı. On dokuz resmî hashtag içeren grup için fark +3,60 puan, yüzde 95 maç kümeli aralık −0,93 ile +8,59 puandır. İki kanonik fikstür etiketli maç yalnızca betimleyici alt gruptur. Beş Mayıs maçı geliştirme pilotunda kaldı.

Ana hesap analysis/run_analysis.py ile üretildi. analysis/audit_primary.py üretim analizini çağırmadan 65 kaynak arşivini tarayarak 3.024 zaman eşleşmesini ham kayıtlardan yeniden kurdu. Geçerli aralık sayıları ve 21 maçın birincil nokta tahminiyle aynı sonucu verdi. 27 birim testi geçti. Temiz Git kopyasında ana tablolar, duyarlılık tabloları ve grafik yeniden üretildi. EuroLeague takvim taraması resmî lig API'sini kullanır.

### Pilot etiket incelemesi

Selim Mayıs pilotundan bağlamı gizlenmiş 11 farklı etiketi inceledi. Yanıtları üç maça özgü, bir başka branş veya olay ve yedi belirsiz örnek olarak kaydedildi. Önceden konuşulmuş genel maç günü etiketinin Türkçe karakter içermeyen yazım çeşidi yeni incelemeden çıkarıldı. Bu tek okuyucunun hedefli semantik incelemesidir. Bağımsız uzman doğrulaması veya sınıflandırma doğruluğu tahmini değildir. Yanıtlara dayanarak ana sözlük değiştirilmedi.

### Takvim ve sıradaki işler

Kullanıcının iç bitirme hedefi 20 Aralık 2026'dır. DSA 210 duyurusundaki resmî final tarihi 10 Ocak 2027'dir. 8 ve 22 Aralık tarihleri IE305 Simulation dersine aittir. GitHub URL teslimi 27 Kasım Forms makbuzuyla doğrulanmıştır. Depo main dalı 3f46e72 commit'iyle eşitlenmiştir. Depo gizli kalır; değerlendirme başladığında görünürlük yeniden kontrol edilir.

Kalan işler, ilgili literatür aramasını daha geniş anahtar sözcüklerle yinelemek, README ve grafiği projeyi ilk kez gören öğrenci açısından son kez gözden geçirmek, akademik kaynakların her iddiasını doğrudan kaynaktan denetlemek, temiz yeniden üretim komutlarını doğrulamak ve son teslim görünürlüğünü kontrol etmektir. Kaynak ve literatür taraması hedeflidir, sistematik derleme değildir. Nota ilişkin garanti verilemez.
