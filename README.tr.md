# Agent Loadouts

[English](README.md) | **Türkçe**

Agent Loadouts, AI Agent Skill ve MCP sunucu profillerini yönetmek için geliştirilmiş yerel bir web panelidir (`127.0.0.1:8765`). Yalnızca Python 3.10+ standart kütüphanesiyle sıfır dış bağımlılıkla çevrimdışı çalışır; Antigravity, Gemini CLI, `skill-switch` ve `mcp-switch` ile uyumludur.

## Hızlı Başlangıç

### Hazır Sürüm Paketi İndirin

- [Agent Loadouts v1.2.1 (Türkçe Sürüm .zip)](https://github.com/YigitKw/Agent-Loadouts/releases/download/v1.2.1/agent-loadouts-tr-v1.2.1.zip)
- [Agent Loadouts v1.2.1 (İngilizce Sürüm .zip)](https://github.com/YigitKw/Agent-Loadouts/releases/download/v1.2.1/agent-loadouts-en-v1.2.1.zip)

### Yapay Zeka Ajanı ile Kurulum

Yardımcı skill'i doğrudan tek komutla kurabilirsiniz:

```bash
npx skills add YigitKw/Agent-Loadouts
```

Veya bu depoyu indirip/klonlayıp Antigravity, Claude Code, Cursor ya da Codex içinde açarak şu komutu verin:

> `AGENTS.md` dosyasını oku, Agent Loadouts'u bilgisayarıma kur ve `agent-loadouts --doctor` ile doğrula.

### Terminalden Kurulum

```bash
git clone https://github.com/YigitKw/Agent-Loadouts.git
cd Agent-Loadouts
python -m pip install --no-deps --no-build-isolation -e .
agent-loadouts
```

İzole kurulum için `pipx install .` veya `uv tool install .` komutlarını da kullanabilirsiniz. Windows'ta `Launch-SwitchUI.bat` (saf İngilizce sürüm için `Launch-SwitchUI-EN.bat`) dosyasına çift tıklayarak, macOS ve Linux'ta `./launch-switch-ui.sh` betiğiyle başlatabilirsiniz.

### Komut Satırı Seçenekleri

```bash
agent-loadouts                 # 127.0.0.1:8765 üzerinde başlatır ve tarayıcıyı açar
agent-loadouts-tr              # Türkçe arayüz + TR/EN terim geçişiyle başlatır
agent-loadouts-en              # Saf İngilizce modda başlatır (TR kontrollerini gizler)
agent-loadouts --port 9000     # Farklı bir yerel port kullanır
agent-loadouts --no-open       # Tarayıcı açmadan yalnızca sunucuyu başlatır
agent-loadouts --doctor        # Başlangıç profillerini hazırlar ve JSON durum raporu basar
agent-loadouts --list-packs    # Hazır açık kaynak skill paketlerini JSON olarak listeler
```

## Kullanım

### İlk Çalıştırma ve Otomatik Tanıma

Yeni bir bilgisayarda `agent-loadouts` veya `agent-loadouts --doctor` çalıştırıldığında mevcut skill klasörünüz ve `mcp_config.json` dosyanız taranır. Aktif kurulumunuzu bozmadan başlangıç profilleri (`default`, `all` ve `minimal`) oluşturulur. `mcp_config.json` içinde geçersiz JSON varsa Agent Loadouts dosyaya dokunmaz ve arayüzde uyarı bandı gösterir.

### Skills ve MCP Sekmeleri

- **Önce seçililer sıralaması:** Seçili profildeki işaretli öğeler üstte (A–Z), işaretli olmayanlar altta (A–Z) sıralanır.
- **Sağa açılan detay bölmesi:** Kartlarda dosya adları kesilmeden tam görünür. Bir karta tıklandığında sol ızgara daralır ve sağda tam açıklama, `SKILL.md` önizlemesi veya maskeli MCP yapılandırması açılır.
- **Geçici Profil:** Hem Skills hem MCP sol menüsünün en üstündeki sabit geçici profil alanıyla kalıcı profil dosyası oluşturmadan anlık kombinasyonları doğrudan diske uygulayabilirsiniz. Dilerseniz bu seçimi tek tıkla yeni bir kalıcı profile dönüştürebilirsiniz.
- **Profil birleştirme ve projeye bağlama:** Skills sol menüsündeki **Birleştir** özelliğiyle iki veya daha fazla kayıtlı profili tek profilde toplayabilir, **Projeye Bağla** butonuyla global klasörü değiştirmeden seçili profili hedef proje dizinine `.agents/skills.json` (`include_only`) olarak aktarabilirsiniz.
- **Çoklu istemci MCP eşitleme:** MCP sekmesindeki hedef istemci çubuğundan Cursor, Claude Desktop, OpenCode, Codex ve Windsurf istemcilerini seçebilirsiniz. Profil aktif edildiğinde, geçici profil uygulandığında veya yedek geri yüklendiğinde tüm seçili istemcilerin `mcpServers` alanı diğer ayarları korunarak otomatik güncellenir. Hedef dosyada dışarıdan eklenmiş yeni bir MCP sunucusu (`aws-mcp` gibi) varsa ezilmeden önce otomatik olarak `library.json` kütüphanesine kurtarılır.
- **Sürümler ve temalar:** Koyu ve Beyaz mod seçimi `localStorage` içinde saklanır. Türkçe sürümde sağ detay paneli içinde teknik terimleri kontrol etmek için bağımsız `TR | EN` geçişi yer alır. İngilizce sürüm (`--edition en` veya `agent-loadouts-en`) yalnızca İngilizce kontroller içerir.
- **Değişikliklerin AI istemcisinde aktif olması:** Bir Skill profili değiştirdikten sonra yeni bir sohbet başlatın (`/` menüsü eski listeyi önbellekte tutuyorsa istemciyi yeniden başlatın). Bir MCP profili değiştirdikten sonra eklenen veya kaldırılan sunucuların devreye girmesi için AI istemcinizi yeniden başlatın (veya MCP panelini yenileyin).

### Kütüphane, Hazır Paketler ve Yedekler Sekmesi

Silme ve ham dosya düzenleme işlemleri profil ekranlarından kaldırılıp **Kütüphane & Düzenle** sekmesine ayrılmıştır:

- **MCP Kütüphanesi:** Uzak Streamable HTTP, yerel Stdio veya ham JSON ile yeni sunucu ekleyebilir, mevcut yapılandırmaları düzenleyebilir veya sunucuyu hem kütüphaneden hem aktif yapılandırmadan kaldırabilirsiniz.
- **Skill Kütüphanesi:** Herhangi bir skill'in `SKILL.md` dosyasını doğrudan düzenleyebilirsiniz. Bir skill kaldırıldığında kalıcı olarak silinmez; zaman damgalı biçimde `backups/deleted_skills/` klasörüne arşivlenir.
- **Hazır Paketler:** Açık kaynak skill koleksiyonlarını (Blender, Unity, Superpowers ve Graphify) **Şimdi Kur** butonuyla yalnızca beyaz listedeki resmi `packs.json` komutlarıyla (`shell=False`) doğrudan kurabilir veya kurulum komutunu kopyalayabilirsiniz.
- **Geri Alma Geçmişi (Yedekler):** Son 10 skill ve MCP geçiş yedeğini tarih ve öğe sayısıyla listeleyip tek tıkla geri yükleyebilirsiniz; geri yükleme öncesinde mevcut durum tekrar yedeklenir.

### Özel Dizinler

Agent Loadouts varsayılan olarak `~/.gemini/config/skills/` ve `~/.gemini/config/mcp_config.json` yollarını yönetir. Farklı bir ajan istemcisi (`~/.agents/skills` veya `~/.cursor/mcp.json` gibi) için başlatmadan önce şu ortam değişkenlerini tanımlayabilirsiniz:

```bash
SWITCH_UI_SKILLS_DIR=/ozel/aktif/skills/yolu
SWITCH_UI_MCP_CONFIG=/ozel/mcp_config.json/yolu
```

---

## Mimari

Arka planda nasıl çalıştığını merak edenler için teknik özet:

### Modül Yapısı

| Dosya | Görev |
| --- | --- |
| `switch_ui/server.py` | Yerel `ThreadingHTTPServer`, REST API uç noktaları, istek güvenlik kontrolleri ve CLI giriş noktaları. |
| `switch_ui/store.py` | Skill, kasa (vault), MCP profil ve kütüphane dosya yönetimi, atomik JSON yazımı, yedekleme ve gizli anahtar maskeleme. |
| `switch_ui/i18n.py` | 77 açık kaynak skill, 18 standart MCP sunucusu, 13 profil şablonu ve 8 yerleşik kategori için doğrulanmış TR/EN sözlük. Tanınmayan yeni skill paketleri `SKILL.md` `category:` alanına veya ortak ön eklerine göre otomatik kategorize edilir ve frontmatter açıklamasına düşer. |
| `switch_ui/packs.json` | Hazır skill paketlerinin meta verileri ve resmi kurulum komutları. |
| `switch_ui/static/index.html` | Derleme adımı gerektirmeyen, çevrimdışı çalışan tek dosya web arayüzü (saf HTML, CSS ve JS). |
| `build_editions.py` | Tek depodan bağımsız Türkçe (`agent-loadouts-tr-v*.zip`) ve saf İngilizce (`agent-loadouts-en-v*.zip`) yayın arşivlerini üretir. |

### Depolama ve Veri Güvenliği

- **Skill geçişleri:** Bir profil aktif edildiğinde seçili olmayan skill klasörleri `~/.gemini/config/skills/` dizininden `~/.gemini/antigravity/skill-switcher/vault/` kasasına taşınır, seçili olanlar geri alınır. Her iki klasörde birden bulunan çakışmalı öğeler atlanır ve raporlanır.
- **MCP geçişleri:** Bir MCP profili aktif edildiğinde her sunucunun güncel ayarları `profiles/library.json` üzerinden çözülür; böylece yenilenmiş bir token eski profil kopyası tarafından ezilmez. `mcp_config.json` içindeki `mcpServers` dışındaki üst düzey alanlar korunur.
- **Atomik yazım ve döngüsel yedek:** JSON dosyaları önce geçici `.tmp` dosyasına yazılıp ardından değiştirilir. Her geçişte `backups/` altına mikrosaniye zaman damgalı anlık yedek alınır ve son 10 yedek saklanır.
- **Kodlama dayanıklılığı:** JSON ve `SKILL.md` okuyucuları UTF-8 BOM (`utf-8-sig`) biçimini destekler; bozuk profil dosyaları paneli çökertmeden atlanır.

### Yerel Güvenlik Kontrolleri

- **Localhost ve başlık doğrulaması:** Sunucu yalnızca `127.0.0.1` arayüzünü dinler; yerel olmayan `Host`, `Origin` veya `Referer` başlıklarını `HTTP 403` ile reddederek DNS rebinding ve siteler arası istekleri engeller.
- **CSRF koruması:** Tüm `POST` ve `PUT` uç noktaları `Content-Type: application/json` başlığını zorunlu kılar (aksi halde `HTTP 415`).
- **Gizli anahtar maskeleme:** `GET /api/state` yanıtı yalnızca maskeli MCP yapılandırmalarını döndürür. `env`, `headers`, URL sorgu parametreleri ve `args` içindeki anahtarlar gizlenir. Ham sunucu JSON'u yalnızca Kütüphane sekmesinde ilgili sunucu seçildiğinde `GET /api/mcp/servers/<name>` üzerinden tekil olarak çekilir.
- **Girdi ve DOM güvenliği:** Profil, skill ve sunucu adlarında dizin geçişi (`..` ve yol ayraçları) engellenir. Arayüzdeki olay işleyicileri HTML ve JavaScript metin bağlamlarını ayrı kaçış fonksiyonlarıyla korur.

## Testler

```bash
python -m unittest discover -v
```

Test paketi, izole geçici ev dizinleri üzerinde 21 otomatik test çalıştırır: depo işlemleri, çeviri bütünlüğü, otomatik kategori algılama, dış MCP sunucu kurtarma, CSRF ve DNS rebinding korumaları, gizli anahtar maskeleme, BOM dosyaları, bozuk profil dayanıklılığı, geri alma geçmişi, proje dışa aktarma, beyaz listeli paket kurulumu ve çoklu istemci MCP eşitleme.

## Lisans

MIT. Ayrıntılar için [LICENSE](LICENSE) dosyasına bakın.
