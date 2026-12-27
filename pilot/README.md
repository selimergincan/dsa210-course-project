# Mayıs 2023 Fenerbahçe pilotu

Mayıs’taki beş maçı etiket ve zaman eşleme kurallarını geliştirmek için kullandık. Bu karşılaşmalar ana analizdeki 21 maça dahil edilmedi. Zaman eşleme pilotunda maçın başlama anından itibaren üç saati ve dört şehri kullandık. Beş maç × dört şehir × altı yarım saat, 120 olası çift verdi.

Ayrı bir [etiket incelemesinde](../analysis/prepare_pilot_blind_audit.py) aynı dört şehir ve Türkiye için hem maçtan önceki hem de başlama anından itibaren üçer saatteki bütün kayıtlardan aday ifadeleri seçtik. [Yanıtlar](../outputs/selim_pilot_responses.csv) bu ikinci çalışmaya ait. Seçilen örnekler, etiketlerin ne sıklıkta doğru eşleştiğini ölçmeye yetmez.

## Kaynak ve tekrar çalıştırma

[Harvard Dataverse V8](https://doi.org/10.7910/DVN/QJA1ZW) içindeki `trends` klasöründen Mayıs 2023 için Turkey, Istanbul, Ankara, Adana ve Antalya dosyalarını aynı dizine indirin. Dataverse dosya numaraları sırasıyla 7275461, 7275432, 7275448, 7275468, 7275440. Dosyaları açmak gerekmez. Betik ek paket kullanmadan Node.js ile çalışır.

    node pilot/compare-trends.cjs data/raw

## Yöntem

Mayıs ayında sahada oynanan beş resmî erkek futbol maçı için başlama anından itibaren üç saat ele alındı. Fikstür kaynakları [TFF kupa arşivi](https://www.tff.org/default.aspx?pageID=1634), [33. hafta](https://www.tff.org/Default.aspx?hafta=33&pageId=1628), [Trabzonspor maçı](https://www.tff.org/Default.aspx?macId=235006&pageID=528) ve [Antalyaspor maçı](https://www.tff.org/Default.aspx?macID=235021&pageID=29). Hükmen sonuçlanan Hatayspor karşılaşması dışarıda.

Betik zamanlama için arşivdeki `as_of` alanını kullanır. Her yarım saat için o aralığın orta noktasına en yakın kaydı seçer. Şehir ve Türkiye listelerinin ikisinde de gözlem olan aralıklar karşılaştırılır. Eşleştirilen 119 çiftin 16’sında iki kayıt arasındaki fark 10 dakikayı aşıyor. Maç adı ve [fikstür tablosundaki](fixtures.json) eşleşme etiketi dışında oyuncular, tek başına kulüp adı ve genel tezahüratlar sayılmaz. Bu kapsam bazı gerçek futbol başlıklarını kaçırabilir. Etiketler keşif sırasında oluşturuldu.

`may-2023.csv` her maç, şehir ve liste derinliği için eşleşmiş aralık sayısını ve dört sonucu içerir. `both` iki listede de eşleşme, `city_only` yalnızca şehir, `national_only` yalnızca ülke, `neither` ikisinde de eşleşme olmamasıdır. 50 derinliği yayımlanan en fazla 50 başlığı içerir. Payda tweet veya kişi sayısı değildir.

## Ana çalışmaya geçerken ne değişti?

Zaman farkını sınırlandıran ikinci Mayıs denetimi, aynı fikstür tablosunu ve aynı beş ham dosyayı kullanır. Ek Python paketi gerektirmez.

    python pilot/audit_pairing.py data/raw

Bu kural her aralıkta önce Türkiye kaydını, sonra buna en yakın şehir kaydını seçer. En fazla 10 dakika zaman farkı ve her iki tarafta en az 10 başlık koşuluyla 120 olası karşılaştırmadan 111’i geçerli. Yukarıdaki Python komutu dört hücreyi her şehir için ekrana yazar. [İlk pilotun tablosu](may-2023.csv) eski eşleme kuralını koruyor.

İlk 10 ile tam listeyi karşılaştırmak, görünürlüğün sıralama derinliğine duyarlılığını gösterir. Mayıs verisinde as_of ve created_at alanları arasında büyük farklar vardır. Bu fark tek başına verinin eskiliğini kanıtlamaz. Gerçek taraftar tepkisinin başlangıcı veya yayılma hızı bu pilotla tahmin edilemez. Art arda alınan gözlemler bağımsız deneyler değildir.

Pilotta hashtag veya takım eşleşmesinin adını kabul ettik. [Ana çalışmada](../PROJE_PROTOKOLU.md) her maçı tek bir etiketle izledik. 19 maçta kaynaklı hashtag, iki maçta fikstürdeki takım eşleşmesini kullandık. Etiketi görünmeyen maçları da paydada tuttuk.
