# session-summary

[English](README.md) · **Türkçe**

**Claude Code'a "nerede kalmıştım?" diye sor, bu klasörde yaptığın bütün oturumların özetini al.**

Bir projeye bir hafta sonra dönüyorsun. Claude ile beş altı oturumda çalıştığını hatırlıyorsun ama neye karar verildiğini, neyin bittiğini, neyin yarım kaldığını hatırlamıyorsun. `git log` commit'leri gösterir, konuşmaları göstermez.

Bu skill, bulunduğun klasördeki Claude Code oturumlarının **hepsini**, o an içinde olduğun oturum dahil, okur ve şunları yazar:

- **Genel durum:** proje ne, neler yapıldı, nerede kalındı, neler hâlâ açık
- **Her oturumun tarihli özeti:** ne istendi, ne yapıldı, nasıl bitti

![session-summary demosu: tek soru, önceki iki Claude Code oturumunun özeti](docs/demo.gif)

<sub>Gerçek veriden hazırlandı: iki Claude Code oturumu küçük bir Pomodoro CLI yazdı, paketteki script bu oturumların kayıtlarını okudu ve Claude özeti bu skill'in adımlarını izleyerek yazdı.</sub>

---

## Kurulum

Claude Code'da şu iki komutu ayrı ayrı mesaj olarak gönder:

```text
/plugin marketplace add serayfirinciogullari/session-summary
```

```text
/plugin install session-summary@session-summary
```

**Elle kurulum:** `plugins/session-summary/skills/session-summary` klasörünü `~/.claude/skills/` içine kopyala.

Python 3 gerekir (sadece standart kütüphane).

## Kullanım

Herhangi bir proje klasöründe Claude Code'u aç ve kendi cümlelerinle sor:

- "nerede kalmıştım?"
- "oturumları özetle"
- "bu projede şimdiye kadar ne yaptım?"
- "session-summary kullan"

İngilizce de anlar (*"where did I leave off?"*). Özet, hangi dilde sorduysan o dilde gelir.

## Nasıl çalışır?

Claude Code her oturumu `~/.claude/projects/<klasör-yolu>/` altında bir JSONL dosyası olarak saklar. Paketteki [`session_digest.py`](plugins/session-summary/skills/session-summary/scripts/session_digest.py) script'i:

1. bu klasörün, `.claude/worktrees/*` worktree'leri dahil, bütün oturum kayıtlarını bulur
2. özet için gereken kısmı alır: senin mesajların, Claude'un her turdaki son cevabı, düzenlenen dosyalar, kullanılan araçlar, git branch'leri ve zamanlar
3. devam ettirilen ya da çatallanan oturumlardaki tekrar eden mesajları atlar, sistem hatırlatmalarını temizler
4. kısa ve tarih sırasına göre bir döküm üretir

Claude yazmadan önce dökümün tamamını okur, çünkü sonraki oturumlar çoğu zaman öncekileri değiştirir ya da geri alır. Güncel durumu ancak bütün zaman çizgisi doğru söyler.

**Gizlilik:** Script senin bilgisayarında çalışır ve sadece yerel oturum kayıtlarını okur. Dosya oluşturmaz, hiçbir yere bir şey göndermez. Döküm, Claude'un okuduğu herhangi bir dosya gibi, o anki Claude Code konuşmana girer.

**Uzun geçmişler:** Oturum sayısı çoksa Claude dökümü parça parça okur. Mesajları `--reply-chars` ve `--user-chars` ile kısaltmak da mümkün.

## Neden yaptım?

Claude Code ile aynı anda birkaç projede çalışıyorum. Birine geri dönmek her seferinde eski oturumları kaydırıp bağlamı yeniden kurmak demekti. Şimdi tek bir soru soruyorum, açık işler dahil bütün hikâyeyi alıyorum.

---

**Seray Fırıncıoğulları** tarafından geliştirildi. Full-stack developer, yapay zekâ destekli araçlar geliştiriyor.
📫 serayfrncol@gmail.com · 💼 [LinkedIn](https://www.linkedin.com/in/seray-firinciogullari/) · Diğer projeler: [GitHub profilim](https://github.com/serayfirinciogullari)

İşine yaradıysa bir ⭐ başkalarının da bulmasına yardım eder.

MIT Lisansı
