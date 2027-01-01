# Fenerbahçe maçlarında ilk 10’un ötesi

Selim Ergincan · DSA 210 · Sabancı Üniversitesi · Son analiz 1 Ocak 2027

[Etkileşimli siteyi aç](https://selimergincan.github.io/dsa210-course-project/) · [İngilizce rapor](README.md) · [Tekrar üretim](EVIDENCE.md#rebuild) · [30 Kasım tasarımı](https://github.com/selimergincan/dsa210-course-project/blob/99c5e1bfc559110a94b75fe92b390a16fe410fed/PROJE_PROTOKOLU.md) · [2 Aralık’ta saklanan metin](outputs/protocol_pre_analysis.md) · [Dosya parmak izleri](outputs/pre_analysis_versions.json)

Bu belge sonuçlar alındıktan sonra güncellendi. İlk analiz 2 Aralık 2026’da yapıldı. O tarihte kaydedilen protokol, sözlük, fikstür ve analiz kodu ayrı tutuldu. Aşağıda önceden belirlenen ölçümle sonuçları gördükten sonra eklenen incelemeleri ayırıyorum.

## Soru ve kısa yanıt

Türkiye ve şehir gündemlerinde bir maçın etiketi ne sıklıkla yalnızca bir tarafta görünüyor? Başlama vuruşuyla birlikte bu oran nasıl değişiyor? İlk 10 yerine arşivdeki tüm sıralara bakarsak aynı sonuca ulaşıyor muyuz?

15 Nisan 2023’te Fenerbahçe–Ankaragücü maçının etiketi `#FBvANK`, Türkiye listesinde 21.10.25’te 4. sırada, İstanbul listesinde 21.08.06’da 11. sıradaydı. İlk 10’da yalnız Türkiye’de görünen etiket, tam listelerde iki tarafta da vardı. O maçta ilk 10’daki uyuşmazlık İstanbul’da 2/6’dan 4/6’ya çıktı. Yedi şehirde düştü, dördünde değişmedi. **12 şehrin ortalaması %22,50’den %9,72’ye indi.**

![15 Nisan’da Türkiye ve İstanbul sıraları. Açık mavi şerit ilk 10’u gösteriyor.](outputs/matchday.png)

**Maçlar başlayınca ilk 10’daki uyuşmazlık nasıl değişti?** Etiket hangi tarafta olursa olsun, yalnızca bir listenin ilk 10’una girdiğinde uyuşmazlık saydık. Başlama vuruşundan önceki ve sonraki üçer saati karşılaştırdık. Her şehre ve maça eşit ağırlık verince 21 maçtaki ortalama değişim **+3,39 yüzde puanı** oldu. %95 güven aralığı −0,77 ile +8,06 puan arasında. Küçük bir azalış da verilerle uyumlu.

**%56 ile %3,85 neden farklı?** Başlama vuruşundan itibaren [1.456 çiftin 100’ünde](outputs/headline_pairs.csv) etiket Türkiye’de ilk 10’a girdi, şehirde giremedi. Şehir listelerinin 56’sında etiket daha alt sıradaydı, 44’ünde hiç yoktu. Aynı 56 kayıt, **100 uyuşmazlığın %56’sını** ve **1.456 karşılaştırmanın %3,85’ini** oluşturuyor. Maç başına tek ifade seçen [dört ayrı kuralda](EVIDENCE.md#does-the-headline-depend-on-the-label) uyuşmazlıklar içindeki alt sıra payı %42 ile %56 arasında değişti.

**Bir sonraki yarım saatte ne oldu?** 100 çiftin 53’ü İstanbul’a aitti. 14 çift son aralıktaydı, birinde sonraki kayıt çifti geçersizdi. Kalan 85 çiftte aynı etiket bir sonraki aralıkta İstanbul’da **6/40**, diğer şehirlerde **36/45** kez ilk 10’daydı. 15 Nisan’da aynı iki Türkiye kaydıyla eşleşen İstanbul’da etiket 11. sırada kalırken İzmir’de 33. sıradan 2. sıraya çıktı. [Bu dört sıralamayı grafikte aç](https://selimergincan.github.io/dsa210-course-project/#followup)

Bu keşifsel karşılaştırmada diğer şehirlerin 45 çifti yalnızca yedi maç ve 12 Türkiye kaydından geliyor. Her iki grubun da aynı Türkiye kaydıyla eşleşip şehirde ilk 10’u kaçırdığı ve bir sonraki gözlemin geçerli olduğu 11 ortak kayda eşit ağırlık verince oranlar %18,2 ve %73,4 oldu. [Dört etiket kuralında](EVIDENCE.md#what-happened-in-the-next-half-hour) fark aynı yönde. Bu kayıtlar insanların ne hızla tepki verdiğini göstermiyor.

**Etiket yoksa maçın adı da mı yok?** 19 Mart’ta saat 19.11.04’te İstanbul listesinde `#ALYvFB` yoktu. Oysa `Alanyaspor - Fenerbahçe` aynı listede 19. sıradaydı. Özgün etiketi içermeyen [44 listenin yedisinde](outputs/fixture_name_pairs.csv) iki takımın adı birlikte geçiyordu. 44 örneğin tamamında, aynı şehirdeki başka bir geçerli yarım saatte özgün etiket listede yer aldı. Bu inceleme başlama anından itibaren üç saatle sınırlı. Mevcut kayıtlara göre 18’inde yalnızca önce, 19’unda yalnızca sonra, yedisinde de her iki tarafta görüldü. Bu yüzden bir etiketin görünmemesinden maçın şehirde konuşulmadığı sonucunu çıkaramayız.

## Fenerbahçe oynamadığında

[Ayrı keşifsel çalışmanın grafiği](https://selimergincan.github.io/dsa210-course-project/#other-clubs) · [Sonuçlara bakmadan kaydedilen plan](extension/PLAN.md) · [151 maç](extension/coverage.csv) · [Hesaplar](extension/comparison.csv)

Ocak–Haziran 2023’te Süper Lig’deki 199 fikstür kaydından hükmen sonuçlanan 29 maçı ve Fenerbahçe’nin oynadığı 19 maçı ayırdık. Kalan 151 maç için [kulüp kodlarıyla](extension/codes.csv) ev sahibi önce gelecek biçimde tek etiket ürettik. 40 maçta aynı etiketi tarihli bir [paylaşımda](extension/sources.csv) da doğrulayabildik. Başka yazımlar gözden kaçabilir. Maçın oynandığı dönemdeki paylaşımlar geriye dönük kanıt sağlıyor.

**İlk 10’u kaçırma.** Maçın başlamasından sonraki üç saatte 42 etiket Türkiye listesinde göründü, 34’ü ilk 10’a girdi. İstanbul’da 8 Mayıs maçı için geçerli üç çift vardı. En az dört çift gerektiğinden bu maç elendi. Kalan 33 maçta [149 Türkiye kaydının](extension/starts.csv) her biri için İstanbul’u en az yedi başka şehirle karşılaştırdık. Önce diğer şehirlerin, sonra maç içindeki kayıtların ortalamasını aldık. Her maça eşit ağırlık verdik.

Etiket İstanbul’da %47,98, diğer şehirlerde %12,25 oranında ilk 10’u kaçırdı. İki oran arasındaki **35,73 puanlık farkın** 17,60 puanı alt sıralardan, 18,13 puanı listede hiç görünmemekten geldi. Zaman pencereleri çakışan maçları birlikte örneklediğimizde %95 bootstrap aralığı +21,35 ile +50,93 puan oldu. Etiketini ayrıca doğruladığımız 24 maçta fark +35,44 puandı.

**Fark maç etiketine özgü mü?** Sonuçları gördükten sonra 30 Aralık’ta iki [keşifsel kontrol](extension/context.csv) ekledik. Aynı 1.745 kayıt çiftinde, Türkiye’nin ilk 10’unda etikete en yakın sıradaki başlıklara baktık. İki komşu eşit uzaklıktaysa ortalamalarını aldık. İstanbul ile diğer şehirler arasındaki fark komşu başlıklarda da +30,30 puandı. Her çiftte etiket ile komşuların sonuçlarını birbirinden çıkarınca ek fark +5,43 puan oldu. %95 bootstrap aralığı −4,54 ile +16,24 puan arasında ve sıfırı içeriyor. İlk 10’daki diğer tüm farklı başlıkları alırsak şehirler arasındaki fark +38,81 puan, maç etiketinin ek farkı ise −3,08 puan (%95 aralık −13,04 ile +8,17). Karşılaştırma değişince ek farkın yönü de değişiyor. Diğer başlıklar da futbolla ilgili olabilir. Bu sonuçlardan futbola özgü bir etki çıkaramayız.

**Şehirlerin kayıt sırası önemli mi?** 149 Türkiye kaydının 142’sinde İstanbul’dan hem önce hem sonra kaydedilmiş başka şehirler vardı. Aynı 142 kayıtta İstanbul’u daha erken kaydedilen şehirlerle karşılaştırınca fark +35,72 puan, daha geç kaydedilenlerle karşılaştırınca +36,14 puandı. İki gruptaki şehirler farklı ve kayıtlar arasında hâlâ dakikalar var. [Hesap yöntemi](extension/README.md#was-the-gap-specific-to-match-hashtags)

**Sonraki yarım saatte hangi gözlemleri sayıyoruz?** İki hesapta da şehirde etiketin ilk 10’u kaçırması ve hemen sonraki çiftin geçerli olması gerekiyor. [Paydaları karşılaştır](extension/entry.csv)

| İlk 10’a giriş | Fenerbahçe hariç İstanbul | Fenerbahçe hariç diğer şehirler | Fenerbahçe maçlarında İstanbul | Fenerbahçe maçlarında diğer şehirler |
|---|---:|---:|---:|---:|
| İzlenebilen tüm çiftler | 12/51 | 81/155 | 6/40 | 36/45 |
| Yalnız birlikte kaçırılanlar | 9/23 | 41/91 | 2/11 | 35/43 |
| Birlikte kaçırılanlar, her maça eşit ağırlık | %56,67 | %59,96 | %28,57 | %86,05 |

Fenerbahçe’nin oynamadığı 28 maçta izlenebilen tüm çiftleri sonradan birlikte sayınca fark 28,73 puandı. Planlanan karşılaştırmada İstanbul ile en az bir başka şehrin aynı Türkiye kaydında etiketi birlikte kaçırmasını aradık. İstanbul’da dışarıda kalan 28 gözlemin yalnız üçünde etiket sonraki yarım saatte ilk 10’a girdi. Kalan 23 ortak kaydı önce maç içinde ortalayıp 15 maça eşit ağırlık verince fark 3,29 puana indi. İstanbul eksi diğer şehirler için sonradan hesaplanan %95 bootstrap aralıkları sırasıyla −50,26 ile −7,09 ve −26,11 ile +20,09 puan. İkinci tahmin, oranların eşit olduğu sonucuna varmak için fazla belirsiz.

33 maçın 25’inde Beşiktaş veya Galatasaray oynadı. Sonradan bu iki kulübü birlikte çıkarınca kalan sekiz maçta ilk 10’u kaçırma farkı +38,03 puan oldu. Sonuçları tüm lige, başka bir döneme veya taraftar davranışına genelleyemeyiz. Bu karşılaştırmayı 21 maçlık ana çalışmanın öncesi ve sonrası hesabından ayrı tuttuk. [Yeniden hesaplama adımları](extension/README.md#reproduce)

## Veri ve özgün katkı

[Ders yönergesindeki](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf) araştırma verisi seçeneğini kullandım. Temel veri Sabancı Viral Lab’ın [#Seçim2023 arşivi](https://doi.org/10.7910/DVN/QJA1ZW), Harvard Dataverse sürüm 8. Resmî fikstür ve tarihli etiket kaynakları bu arşivi tamamlıyor. Ocak–Haziran 2023 için 13 bölgeye ait [78 aylık dosyanın](data/dataverse_manifest.csv) boyutu, MD5 değeri ve sıkıştırılmış içeriği doğrulandı.

| Arşiv bölgesi | Yerel dosya etiketi |
|---|---|
| Türkiye | `Turkey` |
| Adana, Ankara, Antalya, Bursa | `Adana`, `Ankara`, `Antalya`, `Bursa` |
| Diyarbakır, Eskişehir, Gaziantep, İstanbul | `Diyarbakır`, `Eskişehir`, `Gaziantep`, `Istanbul` |
| İzmir, Kayseri, Konya, Mersin | `Izmir`, `Kayseri`, `Konya`, `Mersin` |

Futbol oynuyorum ve Fenerbahçe’yi takip ediyorum. Ayrı şehirlerde aynı maçın gündeme girip girmediğini merak ettim. Bu ilgim vaka seçiminde ve pilotta etiketleri yorumlamamda rol oynadı. Çalışma kişisel sosyal medya geçmişime dayanmıyor.

[Najafi ve arkadaşları (2024, Şekil 6)](https://www.nature.com/articles/s41598-024-58006-w#Fig6) aynı arşivde İstanbul’un gündem başlıklarıyla ayrıştığını göstermişti. [Van Horn ve arkadaşları (2016, s. 9–10)](https://dhq-static.digitalhumanities.org/pdf/000271.pdf#page=9) bir başlığın ülke genelinde görünürken şehirlerde 11. sırada veya daha aşağıda kalabileceğini tartışmıştı. ABD’de topladıkları listeler 10. sırada bitiyordu.

Maçları fikstürden seçtim, etiketi görünmeyenleri de paydada tuttum. Daha uzun listeler sayesinde **aynı kayıt çiftlerinde** etiketin alt sıralarda görünmesiyle dönen listede hiç bulunmamasını ayırabildim. Alt sıradaki 56 kaydın yalnızca beşinde etiket açılış örneğindeki gibi tam 11. sıradaydı. 13 kayıtta 12–20. sıralarda yer alırken 38 kayıtta ilk 20’ye bile girmemişti.

**Yeni bir yöntem kontrolü.** Özgün etiketlerle, iki kayıt arasındaki izin verilen farkı 5, 10 ve 15 dakika yaptığımızda şehir listesinde daha alt sırada görülen etiketlerin payı sırasıyla 51/89 (%57,3), 56/100 (%56,0) ve 56/101 (%55,4) oldu. 5 dakikalık çiftler 10 dakikalık kümenin içinde, o küme de 15 dakikalık kümenin içinde. Bu kontrol, aynı gözlemlerde zaman eşiğinin etkisini gösterir. İki kayıt arasında etiketin sırası değişmiş olabilir. [Hesap ve paydalar](EVIDENCE.md#where-were-the-56)

Mayıs pilotunda “Sivas” ifadesi tek başına hangi maçtan söz edildiğini anlamama yetmedi. İki takımı bilsem de tarih önemliydi. Sivasspor, Fenerbahçe’yi 29 Nisan’da ligde ve 3 Mayıs’ta kupada ağırladı. Bu maçların ilki ana örneklemde, ikincisi pilotta.

**Bir maçın etiketi başka bir maçta da görünüyor mu?** Her maçın kayıtlarında diğer 20 maçın etiketlerini aradım. Aynı Türkiye kaydını yalnızca bir kez sayınca 3.153 liste kaldı. [21 maçın tamamında](outputs/calendar_label_audit.csv) tek bir çakışma buldum. 4 Haziran derbisinde aynı yarım saat içinde 11 listede hem `#GSvFB` hem de 8 Ocak derbisi için seçtiğim `#FBvGS` vardı. Haziran etiketi 11 listede de birinciydi. Ocak etiketi 23 ile 48. sıralar arasındaydı. Örneğin saat 21.11.44’te Türkiye listesinde sıraları 1 ve 27 idi. Bu örnekte ilk 10 sonucu değişmiyor. Yine de tek başına etiketten kullanıcıların hangi maçı kastettiğini çıkaramıyoruz. Bu ek kontrol yalnızca seçilen saat ve etiketleri kapsıyor.

**Mayıs pilotunda kullanılan etiketler de kontrol edildi mi?** [Beş pilot etiketini 21 ana maçta aradım](outputs/pilot_label_overlap.csv). 29 Nisan lig ve 3 Mayıs kupa maçları için aynı ifade seçilmişti (`#SVSvFB`). Kalan 104 etiket–maç eşleşmesinde yalnızca 3 Ocak’ta farklı bir pilot etiketine rastladım. Dokuz listede `#FBvANT` 48–50. sıralarda, aynı listelerde o gün için seçilen `#ANTvFB` de vardı. Bu keşifsel kontrol, ifadelerin farklı fikstürlerde kullanılabildiğini gösteriyor. Hesaba Mayıs kaydı eklenmedi.

## Maçlar ve etiketler

[28 fikstürün](data/fixtures_2023_h1.csv) ikisi hükmen sonuçlandı. Oynanan 26 maçın 19’u Süper Lig, beşi Türkiye Kupası ve ikisi UEFA Avrupa Ligi maçıydı. 3, 7, 18, 24 ve 30 Mayıs’taki beş maçta yöntemi geliştirdik. Ana analiz kalan 21 maçı kapsıyor.

- Her maç için [tek etiket](data/match_labels.csv) belirledik. 19 maçta tarihli kaynağa dayanan hashtag, ikisinde resmî ev sahibi ve deplasman sırasıyla fikstür tablosundaki kısa takım adları kullanıldı. Sponsor ve şirket unvanlarını almadık. Tek takım adları, oyuncular ve genel tezahüratlar yeterli sayılmadı.
- Unicode NFC, Türkçeye göre küçük harfe çevirme, noktalama ve boşluk düzenlemesinden sonra tam eşleşme aradık. Aynı maçı anlatan başka ifadeler kaçabilir. Sevilla ve Fatih Karagümrük deplasmanları ile iç sahadaki İstanbulspor maçında özgün etiket hiçbir sırada bulunmadı. Üç maç da paydada kaldı.
- [Mayıs pilotunda](pilot/README.md) başlama anından itibaren beş maç, dört şehir ve altışar yarım saat kullandık. İlk yöntem iki listeyi aralık ortasına göre ayrı ayrı seçti. 120 çiftin 119’unda iki kayıt bulundu, bunların 16’sında zaman farkı 10 dakikayı aştı. Türkiye kaydına en yakın şehir kaydını seçen yeni yöntemle 111 çift tüm koşulları sağladı.
- Ayrı etiket incelemesinde aynı dört şehir ve Türkiye için maçtan önceki ve başlama anından itibaren üçer saati taradık. [26 uygun adaydan 12 ifade](outputs/selim_pilot_blind_audit.metadata.json) seçildi. Önceden gördüğüm bir ifadenin farklı yazımı çıkarıldı. Şehir, zaman, dönem ve sonuç gizliyken [11 ifadeyi](outputs/selim_pilot_responses.csv) değerlendirdim. Üçünü maça özgü, birini başka branşla ilgili, yedisini belirsiz buldum. Üç özgül yanıt iki maça karşılık geliyor. Beş değerlendirmede gerekçe kaydı yok. Tek okuyucunun bu incelemesinden doğruluk oranı çıkarılamaz. Ana sözlüğü bu yanıtlara göre değiştirmedik.

## Önceden belirlenen yöntem

21 maçın tamamı Türkiye saatiyle 19.00 ile 23.00 arasında başladı. Bu karşılaştırmayla maçla ilişkili değişimleri akşam boyunca gündemde olağan biçimde yaşanan değişimlerden ayıramıyoruz.

**Mayıs pilotu eşleştirme kuralını nasıl değiştirdi?** Türkiye ve şehir kayıtlarını ayrı ayrı yarım saatin orta noktasına göre seçince 119 çiftin 16’sında zaman farkı 10 dakikayı aştı. Sonra aynı yarım saat içindeki şehir kayıtları arasından Türkiye kaydına en yakın olanı seçtik. Böylece bazı aralıklar için farklı bir şehir kaydı bulabildik. Zaman ve uzunluk koşullarıyla [120 aralığın 111’i](outputs/may_pairing_audit.csv) geçerli kaldı. Bu beş maç ana örneklemin dışında tutuldu.

[30 Kasım tarihli Git kaydı](https://github.com/selimergincan/dsa210-course-project/tree/99c5e1bfc559110a94b75fe92b390a16fe410fed) ile [2 Aralık’taki ilk sonuç kaydı](https://github.com/selimergincan/dsa210-course-project/commit/67ea7d86285b405a468e7fbb598afcb8f2574a96) arasında fikstür, etiket sözlüğü ve ana analiz kodu değişmedi. 2 Aralık’ta saklanan protokolün başlığında 30 Kasım tarihi kaldı. Metne kaynaklar ve pilot inceleme notları eklendi. İki yönlü ana soru ve eşleştirme kuralı aynı kaldı. Git geçmişi proje içindeki kararların sırasını gösteriyor. Harici bir ön kayıt yapılmadı.

Birincil soru, ilk 10’daki eşit ağırlıklı ortalama uyuşmazlık farkının sıfırdan farklı olup olmadığıydı. İki yönü de değerlendirdik.

1. Başlama anından önceki üç saati ve bu andan itibaren üç saati altışar yarım saate böldük. Başlangıç dahil, bitiş hariç. İkinci dönem maç sırasını da kapsıyor.
2. Aynı yarım saatte arşivin `as_of` zamanına göre önce orta noktaya en yakın Türkiye kaydını, sonra o kayda en yakın şehir kaydını seçtik. Eşitlikte daha erken kaydı aldık. Hesapta UTC, gösterimde Türkiye saati kullanıldı.
3. [3.024 olası çiftin](outputs/paired_windows.csv) 37’sinde bir kayıt eksikti. 13’ünde zaman farkı 15 dakikayı aştı. Tabloda `selected` olarak işaretli 2.974 çiftin 71’i de ana analizdeki 10 dakika sınırını aştı. Kalan 2.903 çiftin tümünde her iki listede en az 10 başlık vardı. İncelenen pencerelerde [çelişkili veya yinelenen kayıt](outputs/analysis_metadata.json) bulunmadı.
4. Bir tarafta görünen etiket uyuşmazlıktır. İki tarafta da görünmemesi geçerli bir uyumdur. Her maç ve şehirde uyuşmazlık sayısını dönemin geçerli çift sayısına böldük. Her iki dönemde de 6 aralığın en az 4’ü geçerli olan en az 8 ortak şehir gerekiyordu. Tüm maçlarda 12 şehir de koşulu sağladı.
5. Her şehirde ikinci dönemin oranından birincininkini çıkardık. Önce şehirleri, sonra maçları eşit ağırlıkla ortaladık. [Ham kayıtlardan bağımsız hesaplama](outputs/primary_audit.json) ilk 10 farkını 19/560 olarak doğruladı.
6. Her maçın tüm şehir ve zamanlarını bir arada tuttuk. Yerine koyma yöntemiyle 21’er maçlık 10.000 örneklem oluşturduk. Rastgele sayı üretecinin başlangıç değeri 20261130. Alt ve üst sınırlar için örneklem ortalamalarının %2,5 ve %97,5 yüzdeliklerini kullandık. Aynı takım ve sınırlı bir dönem incelendiği için diğer takımlara veya yıllara genelleme sınırlı.

## Payda değişince ne oluyor?

| İlk 10’daki durum | Önce | Başlama anından itibaren |
|---|---:|---:|
| İkisinde de var | 221 | 1.022 |
| Yalnız şehirde | 2 | 0 |
| Yalnız Türkiye’de | 48 | 100 |
| İkisinde de yok | 1.176 | 334 |
| Geçerli çift | 1.447 | 1.456 |

Etiketin en az bir tarafta göründüğü çiftler 271’den 1.122’ye çıktı. [Bu çiftler içindeki ham uyuşmazlık](outputs/visibility_by_depth_phase.csv) 50/271’den (%18,5) 100/1.122’ye (%8,9) indi. 252 maç–şehir grubunun ilk dönemde 133’ünde, ikinci dönemde 36’sında etiket hiç görünmediği için bu koşullu oran tanımsız. Ana hesap her iki tarafta da görünmeyenleri içeriyor ve şehirlerle maçlara eşit ağırlık veriyor.

**21 maçtaki artışla bu düşüş nasıl bağdaşıyor?** Ana hesapta kullanılan ağırlıklarla etiketin en az bir ilk 10 listesinde görünme oranı %18,51’den %77,11’e yükseldi. Göründüğü çiftlerde uyuşmazlık oranı %18,22’den %8,77’ye düştü. İki oranı çarpınca tüm çiftlerdeki uyuşmazlık oranını buluyoruz. Hangi oranı önce değiştirdiğimize göre katkı değiştiği için iki sıranın ortalamasını aldım. Daha sık görünmenin katkısı +7,91 puan, görünürken daha az uyuşmazlık olmasının katkısı −4,52 puan. Toplam +3,39 puan. Bu hesap aynı sonucun iki parçasını gösteriyor. [Hesap ve belirsizlik](EVIDENCE.md#how-can-both-rates-move-in-opposite-directions)

**Aynı maç ve şehirlerde yalnızca paydayı değiştirirsek ne olur?** [Keşifsel kontrolde](EVIDENCE.md#same-matches-and-cities-different-denominators) her iki dönemde de etiketin en az bir ilk 10 listesinde göründüğü 119 maç–şehir grubunu sabit tuttum. Bu 11 maçta şehirleri maç içinde, ardından maçları eşit ağırlıklandırdım. Tüm geçerli çiftlerde uyuşmazlık %9,22’den %13,36’ya çıktı. Etiketin iki ilk 10 listesinde de bulunmadığı çiftleri çıkarınca %27,08’den %14,12’ye indi. Pay aynı kaldı. İki listede de görünmeme durumu maç öncesinde daha yaygın olduğu için paydayı daraltmak ilk dönemin oranını daha çok yükseltti. Görünürlüğe göre seçilen bu alt grup ana analizdeki 21 maçın yerini tutmuyor.

## Liste derinliği ve belirsizlik

**56/100 hangi karşılaştırmalardan geliyor?** Maç başladıktan sonraki 1.456 geçerli çiftte 100 uyuşmazlık, 16 maç ve 54 farklı Türkiye kaydına dayanıyor. Bunların 25’i 19 Ocak’taki Rizespor maçına ait. O maçta 19 kez etiket şehirde 10. sıranın altında kaldı. [Bu maçı çıkarınca](outputs/headline_by_fixture.csv) oran 37/75’e (%49,3), Konyaspor’u da çıkarınca 26/63’e (%41,3) iniyor. Bu iki maçı 56 örneğe en çok katkı yaptıkları için sonradan seçtik. 56/100 gözlenen çiftlerin ham oranıdır. Ana sonuçta ise 21 maça eşit ağırlık veriliyor.

**Şehirde kaçıncı sıradaydı?** [100 karşılaştırmanın saat ve sıralarını](outputs/headline_pairs.csv) tek tek kontrol ettik. Etiket 18 kayıtta 11–20, sekizinde 21–33, 30’unda 34 veya daha sonraki bir sıradaydı. Kalan 44 şehir listesinde yoktu. Açılıştaki 11. sıra yalnızca beş kez görüldü. 33. sıradan sonra bulunan 30 kaydın 17’si Rizespor, 10’u Konyaspor maçındandı.

15 Nisan’da İstanbul’da saat 21.08’de 11. sırada gördüğümüz etiket, saat 23.16’daki kayıtta 49. sıradaydı. Türkiye listesinde ise ikinci sıradaydı ve liste 48’de bitiyordu. İki listeyi de 48’de kesince İstanbul’daki etiketi kaçırıyoruz. 56 örnek arasında bu koşulda kaybolan tek kayıt buydu.

**İlk 20’ye geçince 100 uyuşmazlık nasıl 91’e indi?** Aynı 1.456 çifti izleyince [27 karşılaştırmanın sonucu değişti](outputs/top20_transitions.csv). Değişimin iki yönü var.

| Başlama anından sonraki üç saat | İlk 10’da uyuşmazlık | Çözülen | Devam eden | Yeni | İlk 20’de uyuşmazlık |
|---|---:|---:|---:|---:|---:|
| İstanbul | 53 | 18 | 35 | 1 | 36 |
| Diğer 11 şehir | 47 | 0 | 47 | 8 | 55 |
| **Toplam** | **100** | **18** | **82** | **9** | **91** |

15 Nisan örneğindeki gibi, etiketin iki listede de görünmeye başladığı 18 çiftin tamamı İstanbul’a ve 11 farklı maça ait. Bunların 13’ünde şehir kaydından hemen önceki ve sonraki uygun Türkiye kayıtlarında da etiket ilk 10’daydı. Beşinde iki tarafı birden kontrol edemedik.

Yeni çıkan dokuz uyuşmazlığın tamamı **tek bir Türkiye kaydına** dayanıyor. 6 Nisan’da saat 21.43.55’te `#FBvKYS` Türkiye’de 11. sıradaydı. Eşleşen dokuz şehir listesinde ise ilk 20’de yoktu. Aynı kayıtlarda `Fenerbahçe - Kayserispor` Türkiye’de 22., dokuz şehirde 18–24. sıralardaydı. Bu dokuz çift ilk 10’daki 100 uyuşmazlığın dışında. Tek bir ülke kaydı dokuz karşılaştırmaya girdiği için bunları dokuz bağımsız bulgu gibi yorumlayamayız.

Bu ek incelemede etiketleri seçmek için denediğimiz dört kuralda da çözülen çiftlerin tamamı İstanbul’da kaldı. Konyaspor etiketini ve Kayserispor ifadesini değiştirince sayı 18’den 17’ye indi. Her kuralda yeni çıkan dokuz uyuşmazlık yine tek Türkiye kaydına dayanıyordu. Kayserispor için alternatif etiket 4 Mart’taki lig maçına ait. 6 Nisan’daki kupa maçının etiketi aynı kaldı.

**Maçın adını da ararsak ne değişiyor?** Sonuçları gördükten sonra [21 maçın tamamında](EVIDENCE.md#what-if-we-also-look-for-the-fixture-name) özgün ifadeye ek olarak fikstürdeki iki kısa takım adını ev sahibi önce gelecek şekilde birlikte aradım. Özgün etiketin bulunmadığı 44 şehir listesinin **7’sinde eşleşme adı** 19–24. sıralardaydı. İkisi 19 Mart’ta İstanbul’a, beşi 6 Nisan’da aynı Türkiye kaydıyla eşleşen beş şehre aitti. Kalan 37 listede iki ifade de yoktu. Bu dar kontrol başka yazımları kaçırabilir.

Hashtag kullandığımız 19 maçta, iki ifadeden en az birinin geçtiği şehir listelerinin maç öncesinde 251/809’unda, başlama anından itibaren 35/1.069’unda yalnızca maçın adını bulduk. [Bu 286 kaydın 284’ünde](outputs/name_by_phase.csv) ad 10. sıranın altındaydı. Maç adını eklediğimizde ilk 10 sonucunun çok az değişmesinin nedeni burada görülebiliyor.

İki ifadeden herhangi birini kabul edince [ilk 10’daki değişim](outputs/fixture_names.csv) +3,39’dan +3,26 yüzde puanına indi. Maç öncesinde iki çiftin sınıfı değişti. Başlama anından itibaren 1.456 çiftin ilk 10 sınıfları aynı kaldı. 100 uyuşmazlığın 56’sında özgün etiket, yedisinde yalnız maçın adı daha aşağıdaydı. Bu hesap keşifseldir.

**Etiketi değiştirince ne oluyor?** [Dört kuralı](outputs/headline_sensitivity.csv) aynı 1.456 çiftte denedik. Her kuralda yalnızca Türkiye’de ilk 10’a giren kayıtları yeniden seçtik. I ve İ harflerini eşdeğer sayınca şehirde daha aşağıda yer alanların oranı 56/109 oldu. Konyaspor için maç öncesinde kullanılan `#FBvKNY` etiketini ve 4 Mart için `Kayserispor - Fenerbahçe` adını seçince ilk 100 çiftin 90’ı kaldı, dokuz yeni çift eklendi. Oran 45/99’a indi. Bu değişim Konyaspor etiketinden kaynaklandı. İki kural birlikte uygulandığında oran 45/108 oldu. Dolayısıyla “yarıdan fazla” ifadesi seçilen kurala bağlı. Bu kontrolleri ilk sonuçları gördükten sonra yaptık.

| Kapsam | Önce | Başlama anından itibaren | Değişim (yüzde puanı) | %95 aralık |
|---|---:|---:|---:|---:|
| İlk 10 | %3,37 | %6,77 | +3,39 | −0,77 ile +8,06 |
| Tam listeler | %6,87 | %3,60 | −3,27 | −7,65 ile +0,69 |
| Her çiftte kısa listenin son sırası | %4,01 | %3,66 | −0,34 | −2,42 ile +2,10 |

Maç başladıktan sonraki ilk 10 uyuşmazlıklarını doğrudan sayınca 100/1.456 = %6,87 elde ediyoruz. Tablodaki %6,77 ise maç başına şehirleri eşit ağırlıkla ortalayıp ardından 21 maçın ortalamasını alıyor.

Farklar yuvarlanmamış oranlardan hesaplandı. Önceden belirlenen ilk 5, 10 ve 20 sınırlarında değişim sırasıyla +4,03, +3,39 ve +2,83 puandı. [21 maçın](outputs/fixture_phase_summary.csv) 13’ünde ilk 10’da artış, dördünde azalış, dördünde eşitlik görüldü. Hem ilk 10’da artış hem tam listede azalış altı maçta görüldü. Sıfır olmayan 17 farkın yönünü karşılaştıran [iki taraflı işaret testi](outputs/overall_summary.csv) p = 0,049 verdi. Bu test artış ve azalış sıklığını karşılaştırıyor. Ortalama farkın güven aralığı sıfırı içeriyor.

İşaret testi maçlardaki değişim yönlerinin bağımsız olduğunu varsayıyor. Güven aralığını hesaplarken her maçtaki şehirleri ve saatleri birlikte tuttuk ve maçları bağımsız kabul ederek yeniden örnekledik. Aynı takımı izlediğimiz için birden çok maça yayılan olaylar bu varsayımı zayıflatabilir.

**Sonradan eklenen kontroller.** 1.962 çiftte listeler farklı uzunluktaydı. Her çiftte kısa listenin son sırasında durunca maç öncesi 101 uyuşmazlığın 55’i kayboldu, 13 yeni uyuşmazlık oluştu. İkinci dönemde 53’e yalnızca bir tane eklendi. Bütün listelerde bulunan en derin ortak sıra olan 33’te sabit kesimle fark +3,23 puandı. [Eşit uzunluk hesabı](outputs/equal_depth_audit.csv)

Her maçın ilk 10 değişiminden aynı maçın tam liste değişimini çıkardık. Bu [eşlenmiş farkların](outputs/depth_by_fixture.csv) ortalaması +6,66 puan (%95 aralık +0,58 ile +13,66). İki listeyi de kısa olanın sonunda kesince ilk 10 ile aradaki fark +3,74 puana indi (−0,91 ile +9,15). Bu aralık sıfırı içeriyor. Tam liste değişiminden eşit uzunluk değişimini çıkarınca sonuç −2,92 puan (−6,10 ile −0,34). İlk 10 ile tam liste karşılaştırması planlıydı. Ek [aralıklar](outputs/depth_contrasts.csv) sonuçlardan sonra hesaplandı. Her biri tek bir karşılaştırmaya ait, çoklu karşılaştırma düzeltmesi uygulanmadı.

**Ortanca maçta ne oldu?** [Maç başına değişimlerin](outputs/depth_by_fixture.csv) medyanı ilk 10’da +2,08 puan, tam listelerde sıfırdı. Tam listelerde dokuz maçta azalış, sekizinde eşitlik, dördünde artış görüldü. Gaziantep maçındaki −30,56 puanlık düşüş, maçlar arasındaki farkın büyüklüğünü gösteriyor. Bu ek betimleyici kontrolde de ana ölçüm olarak önceden belirlenen ortalamayı koruduk.

## İstanbul neden önemli?

**Türkiye’de ilk 10’a giren maç etiketi şehirde ne sıklıkla ilk 10 dışında kaldı?** Başlama anından sonraki üç saatte İstanbul’da 53/93 (%57,0), diğer 11 şehrin toplamında 47/1.029 (%4,6). Burada İstanbul’un 121 geçerli çiftinden yalnızca Türkiye’de etiketin ilk 10’a girdiği 93’üne bakıyoruz. İki tarafta da bu koşulun sağlandığı 18 maçın 16’sında İstanbul’un oranı daha yüksekti, ikisinde eşitti. Sonuçları gördükten sonra yaptığımız bu karşılaştırmada [dört etiket kuralına](outputs/conditional_city_misses.csv) göre İstanbul’un oranı %55,6–61,2, diğer şehirlerinki %4,6–5,4 arasında değişti.

![İstanbul’da 53 uyuşmazlığın 25’inde etiket şehrin ilk 10 sırasının altındaydı.](outputs/city-check.png)

**Fark bu maçlara mı özgü?** Aynı çiftlerde Türkiye’de maç etiketinin hemen üstünde ve altında yer alan başlıklara baktık. İlk 10’da iki komşu varsa o çift için iki sonucun ortalamasını aldık. Komşu başlıkların şehrin ilk 10’una girememe oranı İstanbul’da %52,7 ve diğer şehirlerde %3,8 çıktı. Yalnızca 12 şehirle de eşleşen [71 ortak Türkiye kaydında](outputs/national_neighbours.csv) bu oranlar %50,7 ve %4,7, maç etiketininki ise %56,3 ve %5,4 oldu. İstanbul’un ayrışması yakın sıralardaki başlıklarda da görülüyor. Bunların bazıları yine futbolla ilgili olabilir. Bu sonuç farkı Fenerbahçe’ye bağlamaya yetmiyor.

İstanbul’un ilk 10 uyuşmazlık sayısı 8/121’den 53/121’e çıktı. Sonuçları gördükten sonra [her şehri sırayla dışarıda bıraktık](outputs/city_influence.csv). İstanbul olmadan 21 maçın ortalama değişimi +0,32 puan, diğer şehirlerden herhangi biri olmadan +3,41 ile +4,08 puan arasındaydı. Ana sonuç 12 şehrin tamamını içeriyor.

İki dönemde de 125 ayrı Türkiye kaydı vardı. İlk 50 uyuşmazlıkta 13, sonraki 100 uyuşmazlıkta 54 farklı Türkiye kaydı kullanıldı. İki dönemde de tüm geçerli çiftlerde ortanca mutlak zaman farkı 140 saniyeydi. Başlama anından sonra İstanbul kaydı 121 çiftin 108’inde, İzmir kaydı 122 çiftin 103’ünde Türkiye kaydından önce geldi. İzmir’de dört uyuşmazlık vardı. Kayıt sırasından şehirlerin hangisinin önce tepki verdiği çıkarılamaz. Gündem sıraları taraftar sayısı, tweet hacmi veya nedensel etki ölçmez.

**Maç etiketi dışındaki gündem.** Her iki listeden o maç için seçilen etiketi çıkardık. Yazımları aynı kuralla düzenledikten sonra kalan ilk dokuz farklı, boş olmayan başlıktan kaçının iki tarafta da göründüğünü saydık. [Ortak başlık sayısı](outputs/list_context_by_city.csv) İstanbul’da 5,76’dan 3,06’ya, diğer 11 şehrin ortalamasında 7,80’den 8,15’e geldi. Başka futbol ifadeleri listede kalabilir. Bu ek kontrol, farkın nedenini belirlemiyor.

**Benzer akşamlarda da ortak başlık sayısı düştü mü?** İstanbul sonucunu gördükten sonra, karşılaştırma akşamlarının sonuçlarını hesaplamadan önce [seçim kuralını kaydettim](analysis/evening_plan.md). Bir hafta önce veya sonra, aynı saatte, Fenerbahçe’nin oynamadığı günlerde her iki akşamda da geçerli olan yarım saatleri karşılaştırdım. Yeterli kaydı olan 20 maçta ortak başlık sayısı maç akşamlarında ortalama 2,57, diğer akşamlarda 0,75 azaldı. Değişimler arasındaki ortalama fark −1,82 başlık. 20 maçın 17’sinde maç akşamındaki değişim daha düşüktü. [32 karşılaştırma](outputs/evening_pairs.csv) 27 ayrı tarihe dayanıyor. Tarihler tekrarlanıyor ve başka olaylar da gündemi etkileyebilir. Bu keşifsel sonuçtan nedensellik çıkaramayız. [Hesap ve dışlamalar](EVIDENCE.md#did-overlap-also-fall-on-other-evenings)

**İstanbul ile diğer şehirlerin arasındaki fark maç akşamlarında daha mı çok açıldı?** 1 Ocak’ta, önceki sonuçları gördükten sonra bu keşifsel sorunun [hesaplama kuralını kaydettim](https://github.com/selimergincan/dsa210-course-project/blob/4f070755e354fe0f62a62c804d7f60fe2158b09b/analysis/city_evening_plan.md). 20 Fenerbahçe maçı için aynı şehirleri bir hafta önce veya sonra aynı saatlerde karşılaştırdım. Her yarım saatte Türkiye’nin ilk 10’undaki farklı başlıkların ne kadarının şehrin ilk 10’una giremediğini ölçtüm. İstanbul’un oranından diğer şehirlerin ortalamasını çıkardım. Maç etiketinin Türkiye’de ilk 10’a girmesi şartı yoktu.

| İstanbul eksi diğer şehirler, yüzde puanı | Önceki üç saat | Sonraki üç saat | Değişim |
|---|---:|---:|---:|
| Maç akşamı | +20,73 | +53,96 | +33,23 |
| Bir hafta önce veya sonra aynı saatler | +26,84 | +33,27 | +6,43 |

Değişimler arasındaki fark **+26,80 yüzde puanıydı**. 20 maçın 16’sında sonuç pozitifti. 27 karşılaştırma tarihinin beşi tekrarlandığından aynı tarihi paylaşan maçları birlikte örnekledim. 15 gruba dayalı %95 bootstrap aralığı +13,72 ile +39,84 puan. Seçili maç etiketini iki tarihte de çıkarınca fark +26,93 puandı. Karşılaştırma tarihlerinin 10’unda başka Süper Lig maçları oynandı. Bunları çıkardığımda kalan 15 maçta fark +30,80 puandı. Başka futbol başlıkları ve eşzamanlı olaylar listelerde kalabilir. Bu sonuç ayrışmanın nedenini göstermiyor. [Ayrıntılar](EVIDENCE.md#did-the-city-gap-widen-more-on-match-evenings) · [Hesap tablosu](outputs/city_evening_summary.csv)

**Fark maçtan önce de açılıyor muydu?** [Zaman kontrolünde](https://github.com/selimergincan/dsa210-course-project/blob/435dd9c975e841074c9b8d5e8dace94ac9918ffe/analysis/clock_plan.md) 20 maçı ve 32 tarih çiftini sabit tutup her akşamı 90’ar dakikalık dört bölüme ayırdım. Her bölümde maç akşamındaki şehir farkından karşılaştırma akşamındaki farkı çıkardım. Başlamadan önceki iki bölüm arasında bu değer −3,65 puan değişti (%95 aralık −13,41 ile +5,42). Önceden bir açılma olup olmadığı belirsiz. İki akşam arasındaki ayrışma başlama saatinden 90–180 dakika sonra en yüksekti. Kesin başlangıç anını ve nedeni saptayamıyoruz. [Dört bölüm](outputs/city_blocks.csv) · [Yarım saatlik grafik](https://selimergincan.github.io/dsa210-course-project/#city-evenings) · [Yöntem](EVIDENCE.md#when-did-the-gap-widen)

**Grafikte ilk ve son yarım saati aynı grupta karşılaştırırsak ne olur?** Grafiği gördükten sonra eklediğim [kontrolde](outputs/city_endpoints.csv) başlama saatinden sonraki ilk ve altıncı yarım saati karşılaştırdım. Başlangıçtaki 32 tarih çiftinde önce asıl kapsama kuralını uyguladım. Bir şehir için iki akşamda da **maçtan önce en az dört, başlama saatinden itibaren de en az dört ortak yarım saatte** geçerli kayıt gerekiyordu. Bu şehirler arasından ilk ve son yarım saatte iki akşamda da kaydı bulunanları seçtim. Her tarih çiftinde İstanbul’a ek olarak en az yedi şehir aradım ve iki yarım saatte aynı şehirleri kullandım. Önce her maç için tarih çiftlerinin ortalamasını aldım, sonra maçlara eşit ağırlık verdim.

Uygun 19 maç ve 30 tarih çiftinde şehir farkı maç akşamlarında 23,06’dan 80,89 puana, diğer akşamlarda 23,85’ten 40,03 puana çıktı. Altı yarım saatin tamamında aynı şehirleri şart koşunca 11 maç ve 16 tarih çifti kaldı. Bu grup 15 maç sınırının altında kaldığı için tahmin vermedim.

**İki ilk 10 listesinde hiç ortak başlık yoksa ne oluyor?** Önce komşu başlıklarda da İstanbul’un ayrıştığını gördüm. Aynı gün ve saati bir hafta arayla karşılaştırınca bu ayrışmanın maç akşamlarında daha çok arttığını buldum. Bu iki sonuç birbiriyle uyumlu. Maç akşamlarında farkın açılması, nedenin maç olduğu ya da farkın yalnızca maç etiketiyle sınırlı olduğu anlamına gelmiyor.

20 maçın başlama sonrasındaki 117 geçerli İstanbul kaydının 31’inde Türkiye ile ilk 10’da hiç ortak başlık yoktu. 15 Nisan’da saat 23.16’da Türkiye’nin ilk 10’undaki on başlığın dokuzu İstanbul’da daha alt sıralardaydı. Maç etiketi Türkiye’de 2., İstanbul’da 49. sıradaydı. 31 kayıtta toplam 305 ulusal başlık gözleminin 237’si İstanbul’da 10. sıranın altındaydı. İki listeyi kısasının uzunluğunda kesince 235’i kaldı. Her kayıtta İstanbul’un ilk 10’undaki başlıklar en az bir bitişik yarım saatten farklıydı. Bu, kaynağın ne zaman güncellendiğini doğrulamıyor.

Keşifsel incelemede iki akşamdan en az birinde ortak başlık bulunmayan 82 eşleşmenin katkısı +10,618 puan. Diğer 285 eşleşmenin katkısı +16,185 puan. Aynı ağırlıkları koruduğumuzda toplam +26,803 puan, iki ondalığa yuvarlayınca +26,80 puan ediyor. Bu 82 eşleşmeyi çıkarınca 14 maç kalıyor. [Önceden belirlenen 15 maç sınırının](analysis/city_evening_plan.md) altında kaldığı için bu alt gruptan yeni bir tahmin vermedim. [31 kaydın denetimi](EVIDENCE.md#what-if-the-top-tens-shared-nothing) · [Maçlara göre katkılar](outputs/zero_overlap_parts.csv)

**Tekrar eden başlıklar.** Ana analiz arşivdeki sıra numarasını korur. İlk 10 girdi yerine ilk 10 farklı ve boş olmayan başlığı aldığımızda 2.903 çiftin hiçbirinde seçili etiketin görünürlük sınıfı değişmedi. [Hesaplama](analysis/audit_context.py)

**İlk 10’a giremeyen komşu başlıklar da alt sıralarda mıydı?** 100 çiftin 71’inde hem maç etiketi hem de Türkiye’de hemen yanındaki en az bir başlık şehrin ilk 10’una giremedi. Aynı 71 şehir listesinde maç etiketini 36 kez (%50,7) daha aşağıda buldum. İlk 10’a giremeyen komşular için çift başına ortalama %73,2 çıktı. İki komşudan biri daha aşağıda bulunuyorsa çifte ½ puan verdim. Farkın büyük kısmı İstanbul’dan geliyor. Bu [keşifsel karşılaştırmadaki 71 çift](EVIDENCE.md#what-else-was-below-tenth) 51 farklı Türkiye kaydına dayanıyor.

## Sıra sınırını ve şehirleri birlikte değiştirdiğimizde

Her iki listede de 2.903 çiftin tamamını koruyarak ulaşabildiğimiz en derin sıra 33. [Her sabit sınırı](outputs/cutoff_profile.csv) ayrı ayrı uyguladık. 12 şehirle değişim en düşük 15. sırada (+1,83 puan), en yüksek ilk sırada (+7,08 puan). İstanbul’u çıkardığımızda 7, 8, 9, 14 ve 15. sıralarda tahmin negatife döndü. Diğer 11 şehirden herhangi birini tek başına çıkardığımızda tahmin hiçbir sınırda negatife dönmedi.

![Her iki liste aynı sırada kesildiğinde 12 şehrin değişimi mavi, İstanbul çıkarıldığında kalan şehirlerin değişimi kesikli çizgiyle gösteriliyor.](outputs/cutoffs.png)

Bu ek inceleme sonuçları gördükten sonra yapıldı. Aynı 21 maçı ve iç içe geçen sıraları tekrar kullandığımızdan 33 bağımsız sınama sayılmaz. Tam liste hesabı, her listenin kendi son sırasına kadar gider. Sabit sınırlar grafiği 33’ten sonraki sıralar hakkında bilgi vermez.

## Kayıtlar arasındaki birkaç dakika ne kadar önemli?

Sonradan eklediğimiz [zaman kontrolünde](outputs/timing_brackets.csv) her geçerli şehir kaydının hemen öncesindeki ve sonrasındaki Türkiye listelerine baktık. Her ikisi de aynı yarım saatte, şehir kaydına en fazla 10 dakika uzaklıkta ve en az 10 başlık uzunluğunda olmalıydı. Bunlardan biri ana analizdeki Türkiye kaydı olabilir.

15 Nisan’da 21.08.06’daki İstanbul gözleminin iki yanında bu koşulları sağlayan bir çift yoktu. Aynı maçta saat 22.11.40’ta etiket İstanbul’da ilk 10’un dışındaydı. Türkiye’de hem 22.07.01 hem 22.14.46 kaydında ilk 10’daydı.

Başlama anından sonraki 100 uyuşmazlığın 66’sında etiket her iki Türkiye kaydında ilk 10’daydı. 16’sında en az birinde yoktu. 18’inde iki uygun kayıt bulunamadı. İstanbul’un 53 uyuşmazlığı için aynı sayılar sırasıyla 38, 4 ve 11. Bu inceleme aradaki anlarda sıralamanın değişmediğini kanıtlamaz. Zaman kontrolü nedeniyle ana analizden hiçbir çift çıkarılmadı.

**Her yarım saatin ortası yerine başka bir an seçseydim?** Bu keşifsel kontrolde hem Türkiye hem de şehir kayıtları değişebiliyor. Hedef zamanı her aralıkta aynı tutarak 1.800 saniyenin her birini denedim. Aynı 2.903 şehir ve zaman aralığını koruyunca ilk 10’daki değişim 5. dakikada +1,49 puan, 15. dakikada +3,39 puan, 25. dakikada +1,61 puandı. Tüm hedeflerde değerler +1,49 ile +3,41 arasındaydı. Her hedef saniyeye eşit ağırlık verdiğimde ortanca değer +1,61 puandı. Ana tahmin bu aralığın üst sınırına yakın. Kapsama koşullarını her defasında yeniden uyguladığımda sonuç +0,67 ile +3,44 arasında kaldı.

Bunlar kayıt seçimine bağlı değişimler. Ana tahminin güven aralığı hâlâ sıfırı içeriyor. Her yarım saatte sonucu gördükten sonra en düşük veya en yüksek katkıyı veren kaydı özellikle seçersem −1,10 ile +4,86 puanlık uçlara ulaşabiliyorum. Bu iki uç, araştırma kuralını değiştirerek ne kadar oynama yapılabildiğini gösteriyor. [Zamanı değiştir](https://selimergincan.github.io/dsa210-course-project/#clock-check) · [Kural ve sınırlar](EVIDENCE.md#what-if-we-move-the-sampling-time)

## Diğer kontroller

- **Zaman ve kapsam.** [5, 10 ve 15 dakika sınırlarında](outputs/tolerance_sensitivity.csv) fark +3,58 (20 maç), +3,39 ve +3,23 puan (21 maç). [En az 6, 8 veya 10 şehir](outputs/city_coverage_sensitivity.csv) koşullarında sonuç aynı. [Birer maç çıkarılınca](outputs/leave_one_fixture_out.csv) +1,83 ile +4,53 puan arasında.
- **Eksikler.** Eksik ve dışlanan çiftlerin tamamını değişimi en çok azaltacak veya artıracak biçimde doldurunca [olası sınırlar](outputs/missing_pair_bounds.csv) ilk 10 için −0,99 ile +7,01, tam liste için −7,47 ile +0,53 puan. Bu uç senaryolar eksik çiftlerin yaratabileceği farkı gösteriyor. Bunları sonuçları gördükten sonra hesapladık.
- **Etiket ve zaman.** [19 hashtag ile](outputs/label_type_sensitivity.csv) sonuç +3,60 puan. Tarihli kaynağın maçtan önce yayımlanması ilk koşullar arasında yoktu. [Kaynak zamanlarını denetleyince](outputs/label_source_timing_audit.csv) Konyaspor için maç öncesi farklı etiketi, Kayserispor için fikstür adını kullanarak yeniden hesapladık. [Sonuç](outputs/source_timing_sensitivity.csv) +3,33 puan. Bu iki maçı çıkarınca +2,86 puan.
- **Yazım.** 24 Nisan’daki İstanbulspor maçı için [yayıncı paylaşımında](https://www.sporekrani.com/haberler/82436/bedava-canli-mac-izle-fenerbahce-istanbulspor-24-nisan-bein-link) `#FBvİST`, seçilen 65 ayrı arşiv listesinde ise `#FBvIST` yazıyor. Türkçe küçük harfe çevirme kuralımız bu ifadeleri ayrı tutuyor. Yazım duyarlılığını ölçmek için 21 maçın tüm başlık ve etiketlerine özgün normalleştirmeden sonra aynı ek dönüşümü uyguladık (`ı → i`, çıktıda `fold_i`). Yalnızca İstanbulspor maçında, başlama saatinden sonraki 68 çiftin sınıfı değişti. Bu çiftlerin 59’unda iki listede de, dokuzunda yalnız Türkiye listesinde etiket bulundu. Özgün sözlük ve ana hesap korundu. İlk 10, tam liste ve çift başına eşit uzunluk sonuçları sırasıyla +4,03, −2,63 ve +0,30 puana geldi. Sonuncunun yönü yazım kuralıyla değişiyor.
- **Üç maçta neden hiç eşleşme yoktu?** Aynı listelerde `Sevilla - Fenerbahçe` 149 listenin 49’unda, `#FKGvFB` 137 listenin 73’ünde, `#FBvIST` 148 listenin 65’inde bulundu. 10 Nisan’da `#FKGvFB` başlama saatinden önce Türkiye’de 8. sıradaydı. Bu etiketi bağımsız bir maç öncesi kaynakta doğrulayamadım. [Yalnızca bu üç maçın ifadelerini değiştirince](EVIDENCE.md#what-was-in-the-three-windows-with-no-label-hit) ortalama fark +3,87 puana, alt sıra oranı 57/117’ye (%48,7) geldi. Üç ifadeyi sonuçları gördükten sonra seçtiğim için bu hesap keşifseldir.
- **Diğer olaylar.** [EuroLeague takviminde](outputs/euroleague_calendar_screen.csv) 19 Ocak, 16 Mart ve 6 Nisan’da Fenerbahçe Beko’nun başlangıç saatleri futbol pencerelerinin içindeydi. Üç maç da tutuldu. Tarama diğer müsabakaları veya gündem olaylarını kapsamıyor.

## Literatür karşılaştırması

Yenilik iddiamızı 18 doğrudan veya yakın birincil çalışmayla karşılaştırdık. 2 Aralık 2026’da “local/national Twitter trends”, “city/country trending topics football/sports”, “football match Twitter activity before kickoff”, “Twitter trend lists sports match”, “geotagged football event detection” ve “spatial coverage of trending topics” kavramlarıyla hedefli arama yaptık. 3 Aralık'ta aramayı “top-50 ranked Twitter trends”, “trend rank depth/top-10 list dynamics”, “spatio-textual affinity city Twitter” ve “matchday hashtags transient publics Twitter” terimleriyle genişlettik. Annamoradnejad ve Habibi’nin ilk 50 trend çalışmasını, Hu ile Kejriwal’in şehirler arası tweet benzerliği çalışmasını ve Bruns ile Moon’un maç günü etiketleri hakkındaki çalışmasını da karşılaştırmaya ekledik. Yayınevi, DOI veya yazar arşivindeki birincil metinleri açıp yöntem ve veri kapsamını kontrol ettik. Bu sistematik bir veri tabanı taraması değildir. Tüm veri tabanları, diller ve eşanlamlı terimler tüketilmedi. Bu nedenle tarama “ilk çalışma” iddiasını destekleyemez.

| Çalışma | Veri ve soru | Bizim konumuzla örtüşen taraf | Bu projeden ayrıldığı nokta |
|---|---|---|---|
| Najafi ve ark. (2024), [First public dataset to study 2023 Turkish general election](https://doi.org/10.1038/s41598-024-58006-w) | Aynı arşivde Türkiye ve 12 şehrin trendlerini 10 dakikada bir toplar; Türkiye ilk-10 trendlerinin görünme süresi/frekansını ve şehir–ülke benzerliğini inceler | Bu çalışma aynı arşiv, zamansal görünürlük, ilk-10 trend listeleri ve şehir–ülke ilişkisini zaten kapsar; bunlar tek başına projemizin yeniliği değildir | Biz fikstürden önceden seçilmiş her Fenerbahçe maçı için kaynaklı tek etiketi, eşlenmiş yarım saatlik Türkiye–şehir listelerinde maç önü/sonrası karşılaştırıyor ve ilk 10 ile tüm dönen girdileri aynı eşleşmelerde duyarlılık olarak ölçüyoruz |
| Varol ve ark. (2014), [Evolution of Online User Behavior During a Social Upheaval](https://varollab.com/data/publications/files/2014-websci-gezi.pdf) | 2013 Gezi döneminde 27 gün boyunca Türkiye ve 12 şehirde ilk 10 başlık, 10 dakikada bir | Tablo 3 ülke ve şehir düzeyinde öne çıkan başlıkları verir. Şekil 3, şehir çiftlerinde başlıkların görülme sıklıklarının kosinüs benzerliğini gösterir. | Biz bir maç etiketinin aynı zaman aralığında yalnızca şehir ya da yalnızca ülke listesinde görülmesini sayıyoruz. Maç başlangıcının iki tarafındaki değişimi aynı kayıtların ilk 10 sırası ve tamamı üzerinden ölçüyoruz. |
| Ferrara, Varol, Menczer ve Flammini (2013), [Traveling Trends](https://doi.org/10.1145/2512938.2512956) | ABD’de 63 şehir ve ülke trend listelerinin 50 gün boyunca 10 dakikada bir izlenmesi; 11 binden fazla trendin şehirler ve ülke düzeyindeki yayılımı | Bu, yerel ve ulusal resmî trend listelerini, zaman damgalarını ve ilk 10 görünürlüğünü kullanan en yakın tasarım akrabalarımızdan biridir; genel şehir–ülke trend görünürlüğü veya yayılımı yeni değildir | Trendlerin şehirler arası ortaya çıkış/yayılım ağını inceler; Fenerbahçe fikstürüne göre önceden tanımlanmış tek maç etiketlerinin eşlenmiş maç önü–sonrası görünürlüğünü veya aynı kayıt çiftinde ilk 10/tüm arşiv listesini kıyaslamaz |
| Naaman, Becker ve Gravano (2011), [Hip and Trendy](https://doi.org/10.1002/asi.21489) | New York kullanıcılarından 48 milyondan fazla tweet ve resmî yerel trendler; trend türlerini ve bunların özelliklerini sınıflandırma | Yerel resmî trend başlıklarını inceler; futbol maçı ve yerel olay örnekleriyle olay/olay-dışı trend ayrımını ele alır | Tek bir şehirde trend türlerini ve ilişkili tweetleri karakterize eder; maç fikstüründen seçilmiş tek etiketi şehir–ülke listelerinde eşlenmiş maç önü/sonrası pencerelerde veya liste derinliklerinde karşılaştırmaz |
| Wijnants, Blazejczak, Quax ve Lamotte (2014), [TweetPos](https://doi.org/10.5220/0004943502570266) | Coğrafi etiketli futbol tweetlerinin saatlik dağılımı; Belçika millî takımının iki Dünya Kupası eleme maçı çevresinde RodeDuivels etiketinin coğrafi yayılımı | Futbol olayını ve maç etiketi taşıyan içeriğin zaman/coğrafya boyunca görünürlüğünü doğrudan inceler; olay çevresi futbol sosyal medya analizi yeni değildir | Tweet sayısı ve tweetlerin coğrafi kökenini ölçen bir görselleştirme aracıdır; resmî şehir/ülke trend listelerinde eşlenmiş maç önü/sonrası uyuşmazlık veya liste derinliği duyarlılığı ölçmez |
| Abdelhaq, Sengstock ve Gertz (2013), [EvenTweet](https://doi.org/10.14778/2536274.2536307) | Avrupa’dan coğrafi etiketli tweet akışı; Euro 2012 sırasında futbol maçlarının yerini ve başlangıç zamanını çevrimiçi saptama | Futbol maçını, zaman ve coğrafyayı Twitter verisinde birlikte ele alır; olay çevresinde konum-zaman analizi yeni değildir | Gerçek zamanlı olay saptama algoritmasıdır; resmî şehir/ülke trend listelerindeki sıralı başlıkları veya fikstürden seçilen etiketi eşlenmiş fazlarda ve liste derinliklerinde karşılaştırmaz |
| Patroumpas ve Loukadakis (2016), [Monitoring Spatial Coverage of Trending Topics in Twitter](https://doi.org/10.1145/2949689.2949716) | Coğrafi etiketli tweet akışlarında belirli bir konunun yerel hücrelerdeki kapsamının ve zaman içindeki genişleme/daralmasının gerçek zamanlı izlenmesi | Trend konularının mekânsal ve zamansal değişimini doğrudan ele alır; coğrafi kapsam değişimini incelemek tek başına yeni değildir | Tweet düzeyindeki mekânsal kapsam algoritmasını inceler; resmî şehir–ulusal listelerin sıralı girdilerini veya fikstürle önceden belirlenen maç pencerelerini karşılaştırmaz |
| Albishry, Crick, Fagade ve Tryfonas (2018), [Popularity and Geospatial Spread of Trends on Twitter](https://doi.org/10.1007/978-3-319-98443-8_16) | 2016–2017’de yedi Orta Doğu ülkesinde bir yıllık Twitter trend verisi; trendlerin yerler ve ülkeler arasındaki yayılımı | Bölgesel/national trend verisini ve coğrafi yayılımı inceler; Türkiye dışındaki yakın bağlamdır | Tek tek trend içeriğini çözümlemekten çok trend yayılım grafiğini ele alır; şehir–ülke eşlenmiş maç pencereleri ve maç-özgü görünürlük sonucu yoktur |
| Van Horn, Beveridge ve Morey (2016), [Attention Ecology: Trend Circulation and the Virality Threshold](https://dhq-static.digitalhumanities.org/pdf/000271.pdf#page=9) | ABD genelinde ve dokuz şehirde beş dakikada bir kaydedilen ilk 10 başlığı inceler | Şehirde 11. sırada veya altında kalan bir başlığın ülke listesinde önce görünebileceğini tartışır | Burada maç fikstürüyle zamanları seçiyor, aynı şehir kaydında 10. sıranın ötesini okuyarak alt sıraları ve listede bulunmayan etiketleri ayrı sayıyoruz |
| Annamoradnejad ve Habibi (2019), [A Comprehensive Analysis of Twitter Trending Topics](https://doi.org/10.1109/ICWR.2019.8765252) | 2018'de Trends API'den dönen ilk 50 küresel trend; trend sırası, süre, tekrar ve ilk-10'a erişme gibi dinamikler | Tam dönen listeyi ve ilk 10'a girişle ilişkili dinamikleri incelemesi, liste derinliği ve sıralı trendlerin zaman içindeki değişiminin kendi başına yeni olmadığını gösterir | Küresel trendlerin genel dinamiklerini inceler; fikstürden önceden belirlenen tek maç etiketini eşlenmiş şehir–Türkiye listelerinde maç öncesi/sonrası kıyaslamaz |
| Hu ve Kejriwal (2022), [Measuring Spatio-Textual Affinities in Twitter between Two Urban Metropolises](https://doi.org/10.1007/s42001-021-00129-5) | New York ve Los Angeles'tan coğrafi etiketli tweetler; hashtag ve metin gömmeleriyle mekânsal/metinsel benzerlik | Şehirler arasındaki Twitter içeriği benzerliğini hem coğrafi hem metinsel ölçekte inceler | Kullanıcı tweetlerinden benzerlik çıkarır; resmî sıralı şehir/ülke trend listelerini veya maç fikstürüne göre eşlenmiş pencereleri karşılaştırmaz |
| Öztürkcan ve ark. (2019), [Türkiye liglerinde futbol tweetleri](https://doi.org/10.1080/0144929X.2019.1583284) | 2013 ve 2018 Türk ligleri için gerçek zamanlı tweet akışları; maç öncesi, maç sırası ve sonrası tweet hacmi | Türk futbolu ve maç çevresindeki zaman pencereleri örtüşür | Tweet hacmi/ileti davranışı ölçer; şehir ve Türkiye gündem listelerindeki başlık sırası veya görünürlüğünü ölçmez |
| Lemoine-Rodríguez ve ark. (2026), [29 şehirde çevrimiçi söylem](https://doi.org/10.1016/j.cities.2026.107696) | 29 şehirden Yılbaşı çevresindeki altı günlük tweet örnekleminde konu modelleme; konuları coğrafi yayılım, dil çeşitliliği ve kullanıcı davranışı açısından karşılaştırma | Çok şehirli Twitter söyleminin bölgesel ve küresel dağılımını inceler; şehirler arası dijital konu yayılımı yeni değildir | Tweet içeriğinden çıkarılan konu yayılımını ölçer; Twitter’ın sıralı şehir/ülke trend listelerini, fikstürle önceden belirlenmiş maçları veya maç başlangıcına göre eşlenmiş pencereleri incelemez |
| Wunderlich ve Memmert (2022), [Premier League maçlarında Twitter verisi](https://doi.org/10.1007/s13278-021-00842-z) | 404 Premier League maçından yaklaşık 1,77 milyon analiz tweeti; maç içi tweet hacmi, dil/duygu özellikleri ve goller çevresindeki değişim | Futbol maçlarına göre zaman pencereleri kurar ve maç içindeki Twitter etkinliğinin nasıl değiştiğini ölçer; maç çevresi sosyal medya analizi yeni değildir | Maç hashtagli tweet akışının hacim ve içerik özelliklerini inceler; şehir ve Türkiye trend sıralarındaki aynı maç etiketini eşleştirmez veya ilk 10/tam listeyi karşılaştırmaz |
| Higham ve ark. (2014), [Anticipating Activity in Social Media Spikes](https://arxiv.org/abs/1406.2017) | İngiltere Premier Ligi teknik direktör haberi ve Bundesliga maçı çevresinde Twitter etkinliği; ağ yapısıyla etkinlik sıçramalarını modelleme | Futbol olayı çevresinde Twitter verisini ve zamansal etkinlik değişimini inceler; konuya en yakın olay-temelli çalışmalardan biridir | Kullanıcı/tweet etkinliğini tahmin eder; Türkiye ile şehirlerin trend listelerindeki etiket görünürlüğünü veya liste derinliğini eşleştirmez |
| Akpınar (2022), [derbi hashtag analizi](https://doi.org/10.52693/jsas.1214612) | Galatasaray–Beşiktaş derbisi için `#GSvBJK` etiketli 49.258 tweet; hashtag, emoji ve n-gram analizi | Maça özgü etiketin kullanımı ve Türk futbolu doğrudan örtüşür | Tek maçın tweet içeriklerini inceler; eşlenmiş şehir–ülke trend listesi veya liste derinliği karşılaştırması yapmaz |
| Bruns ve Moon (2019), [One Day in the Life of a National Twittersphere](https://doi.org/10.2478/nor-2019-0011) | Avustralya Twittersphere'inin 22 Mart 2017 tarihli 24 saatlik etkileşim ağı; maç günü etiketlerinin geçici spor kamuları oluşturmadaki rolünü tartışır | Ulusal Twitter bağlamını ve maç etiketleriyle oluşan geçici spor topluluklarını inceler; tek bir etiketle maçı izleme fikrinin kendisi yeni değildir | Hesaplar arası etkileşim ve hashtag kullanımı incelenir; sıralı şehir/ülke trend listeleri, eşlenmiş maç önü/sonrası pencereleri veya liste derinliği kıyaslanmaz |
| Tabuk ve Karadağ (2022), [dört kulübün kurumsal Twitter hesapları](https://doi.org/10.30769/usbd.1211775) | Dört büyük kulübün 1 Ağustos 2019–10 Ağustos 2020 tarihli resmî gönderileri; hashtag ve içerik kullanımı | Türk kulüplerinin hashtag pratikleri ile futbol/diğer branş ayrımı için bağlam sağlar | Kulüplerin yayımladığı gönderileri inceler; kullanıcıların şehir/ülke trend listelerini incelemez |

## Katkı ve tekrar üretim

Vaka seçimi ve pilot yanıtları bana ait. Kaynak tarama, kod, hesap kontrolleri, yazım, arayüz ve kapak görselinde yapay zekâ desteği kullandım. ChatGPT ile çalıştım. Claude hesapları ve yorumları inceledi. Başka akşamlarda da şehirleri karşılaştırmayı, görünürlüğün katkısını hesaplamayı ve farkı yarım saatlik grafikte göstermeyi önerdi. [Kod ve çalıştırma sırası](EVIDENCE.md#rebuild) · [Görsel ve yazı tipi kaynakları](docs/assets/credits.md)
