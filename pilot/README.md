# Mayıs 2023 Fenerbahçe pilotu

Bu yerel çalışma, DSA 210 için bir araştırma sorusunun uygulanabilirliğini inceler. Mayıs’taki beş maçın sonuçları keşif aşamasına aittir ve etiket/eşleme kurallarını geliştirmek için kullanılmıştır. Bu nedenle bu beş karşılaşma ana doğrulayıcı analizden çıkarılmış, ana tahminlerle birleştirilmeyecektir.

## Kaynak ve tekrar çalıştırma

[Harvard Dataverse V8](https://doi.org/10.7910/DVN/QJA1ZW) içindeki `trends` klasöründen Mayıs 2023 için Turkey, Istanbul, Ankara, Adana ve Antalya dosyalarını aynı dizine indirin. Dataverse dosya numaraları sırasıyla 7275461, 7275432, 7275448, 7275468, 7275440. Dosyaları açmak gerekmez. Betik ek paket kullanmadan Node.js ile çalışır.

    node pilot/compare-trends.cjs "VERI_KLASORU"

## Yöntem

Mayıs ayında sahada oynanan beş resmî erkek futbol maçı için başlama anından itibaren üç saat ele alındı. Fikstür kaynakları [TFF kupa arşivi](https://www.tff.org/default.aspx?pageID=1634), [33. hafta](https://www.tff.org/Default.aspx?hafta=33&pageId=1628), [Trabzonspor maçı](https://www.tff.org/Default.aspx?macId=235006&pageID=528) ve [Antalyaspor maçı](https://www.tff.org/Default.aspx?macID=235021&pageID=29). Hükmen sonuçlanan Hatayspor karşılaşması dışarıda.

Betik zamanlama için arşivdeki `as_of` alanını kullanır. Her yarım saat için o aralığın orta noktasına en yakın kaydı seçer. Şehir ve Türkiye listelerinin ikisinde de gözlem olan aralıklar karşılaştırılır. Eşleştirilen 119 çiftin 16’sında iki kayıt arasındaki fark 10 dakikayı aşıyor. Maç adı ve [fikstür tablosundaki](fixtures.json) eşleşme etiketi dışında oyuncular, tek başına kulüp adı ve genel tezahüratlar sayılmaz. Bu kapsam bazı gerçek futbol başlıklarını kaçırabilir. Etiketler keşif sırasında oluşturuldu.

`may-2023.csv` her maç, şehir ve liste derinliği için eşleşmiş aralık sayısını ve dört sonucu içerir. `both` iki listede de eşleşme, `city_only` yalnızca şehir, `national_only` yalnızca ülke, `neither` ikisinde de eşleşme olmamasıdır. 50 derinliği yayımlanan en fazla 50 başlığı içerir. Payda tweet veya kişi sayısı değildir.

## Sonraki araştırma kararı

Zaman farkını sınırlandıran ikinci Mayıs denetimi, aynı fikstür tablosunu ve aynı beş ham dosyayı kullanır. Ek Python paketi gerektirmez.

    python pilot/audit_pairing.py "VERI_KLASORU"

Bu kural her aralıkta önce Türkiye kaydını, sonra buna en yakın şehir kaydını seçer. En fazla 10 dakika zaman farkı ve her iki tarafta en az 10 başlık koşuluyla 120 olası karşılaştırmadan 111’i geçerli. Şehirlerin dört hücreye dağılımı ve ana çalışma planı [proje protokolünde](../PROJE_PROTOKOLU.md) yer alıyor.

İlk 10 ile tam listeyi karşılaştırmak, görünürlüğün sıralama derinliğine duyarlılığını gösterir. Mayıs verisinde as_of ve created_at alanları arasında büyük farklar vardır. Bu fark tek başına verinin eskiliğini kanıtlamaz. Gerçek taraftar tepkisinin başlangıcı veya yayılma hızı bu pilotla tahmin edilemez. Art arda alınan gözlemler bağımsız deneyler değildir.

Ana çalışmadan önce etiket, eşleştirme ve fikstür kapsamı kurallarını sabitleyin. Mayıs'tan ayrı bir dönemde, sıfır eşleşmeli maçlar dahil tüm uygun fikstürleri inceleyin. Ulusal listeyi bir şehrin yerine kullanmanın hangi maçlarda, hangi yönde fark yarattığını raporlayın. Gündemleri oy verme davranışı, taraftar sayısı veya seçimlerin nedensel etkisi olarak yorumlamayın.
