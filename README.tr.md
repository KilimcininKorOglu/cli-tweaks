# cli-tweaks

[English](README.md)

Claude Code için planlama, audit, kod taraması ve daha fazlasını ekleyen skill koleksiyonu. Hepsini tek plugin olarak bilgisayarınıza veya bulut oturumlarına kurabilir ya da istediğiniz skill'leri skill dizininize kopyalayabilirsiniz.

## Skill'ler

| Skill                          | Komut                           | Açıklama                                                                                                                                                   |
|--------------------------------|---------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `task-plan`                    | `/task-plan`                    | PRD'yi özelliklere ayırma ve otonom yürütme                                                                                                                |
| `bug-report`                   | `/bug-report`                   | Genel hata analizi ve `BUG-REPORT.md` yazan odaklı audit subcommand'leri                                                                                   |
| `initialize`                   | `/initialize`                   | Kod tabanını tarayarak AGENTS.md oluşturur                                                                                                                 |
| `redate-commits`               | `/redate-commits`               | Commit tarihlerini seçilen aralığa yayar, güvenli iş akışı uyarıları verir                                                                                 |
| `frontend-design`              | `/frontend-design`              | 28 siteli tasarım kataloğu ile frontend kod üretimi                                                                                                        |
| `version-update-skill-creator` | `/version-update-skill-creator` | Projeyi tarayarak versiyon güncelleme skill'i oluşturur                                                                                                    |
| `draft-to-article`             | `/draft-to-article`             | Taslakları X Articles, LinkedIn veya Medium/Substack formatına dönüştürme                                                                                  |
| `ios-uikit`                    | `/ios-uikit`                    | 20 referans belgeyle programatik UIKit geliştirme                                                                                                          |
| `ios-simulator`                | `/ios-simulator`                | 22 Node.js script ile iOS simülatör otomasyonu                                                                                                             |
| `audit-replay`                 | `/audit-replay`                 | Kullanıcı eylem takibi, audit event logging ve rrweb session replay                                                                                        |
| `http-cache`                   | `/http-cache`                   | ETag ve Cache-Control header'ları ile HTTP caching uygulaması                                                                                              |
| `add-log`                      | `/add-log`                      | Merkezi request, audit ve application logging ekler                                                                                                        |
| `goal-prep`                    | `/goal-prep`                    | Serbest metni doğrulanabilir `/goal` tamamlanma koşuluna dönüştürür                                                                                        |
| `handoff`                      | `/handoff`                      | Yeni bir oturumun işe bu konuşma olmadan devam edebilmesi için ölçülmüş bir devir metni yazar                                                              |
| `check-golang`                 | `/check-golang`                 | Dört Go taraması (govulncheck, gosec, golangci-lint, modernize) çalıştırıp sıralı rapor üretir                                                             |
| `check-swift`                  | `/check-swift`                  | Dört Swift taraması (dependency-check, semgrep, SwiftLint, swift-format) çalıştırıp sıralı rapor üretir                                                    |
| `check-rust`                   | `/check-rust`                   | Dört Rust taraması (cargo-audit, cargo-deny, clippy, edition kontrolü) çalıştırıp sıralı rapor üretir                                                      |
| `check-js`                     | `/check-js`                     | Dört JS/TS taraması (paket audit, semgrep, ESLint, knip) çalıştırıp sıralı rapor üretir                                                                    |
| `check-php`                    | `/check-php`                    | Beş PHP taraması (composer audit, Progpilot taint, Semgrep, PHPStan, Rector) ve PHPMD complexity gate çalıştırıp sıralı rapor üretir                       |
| `check-python`                 | `/check-python`                 | Dört Python taraması (pip-audit, bandit, Semgrep, ruff), ruff pyupgrade tier'ı, `C901` complexity gate ve config varsa mypy çalıştırıp sıralı rapor üretir |
| `check-kotlin`                 | `/check-kotlin`                 | Dört Kotlin taraması (dependency-check, semgrep, detekt, ktlint), detekt complexity gate ve isteğe bağlı Android Lint çalıştırıp sıralı rapor üretir       |
| `go-time-int64`                | `/go-time-int64`                | Sıcak Go struct'larındaki `time.Time` alanlarını `int64` ile değiştirip bellek ve GC yükünü azaltır                                                        |
| `pg-fair-queue`                | `/pg-fair-queue`                | Write-time block-ID round-robin ile adil multi-tenant Postgres task queue tasarlar                                                                         |
| `pg-insert-perf`               | `/pg-insert-perf`               | Buffer'lı batch veya COPY ve doğru boyutlu pool ile Postgres insert'lerini hızlandırır                                                                     |
| `pg-payload-offload`           | `/pg-payload-offload`           | Soğuk Postgres payload'larını partition write-and-swap ile object storage'a taşır                                                                          |
| `rust-mem-layout`              | `/rust-mem-layout`              | Toplu oluşturulan Rust struct'larının bellek ayak izini ve allocation sayısını düşürür                                                                     |
| `release-notes-writer`         | `/release-notes-writer`         | Bir git aralığındaki commit'leri sınıflandırır, iç değişiklikleri eler ve kullanıcıya yönelik changelog girdileri yazar                                    |
| `mermaid-author`               | `/mermaid-author`               | Markdown dokümanları için Mermaid diyagramları yazar ve her bloğun ayrıştırıldığını doğrular: flowchart, sequence, ER, class, state, C4, Gantt, journey    |
| `seo-audit-fix`                | `/seo-audit-fix`                | Klasik ve AI arama optimizasyonunu denetler ve düzeltir: tarama, sitemap, başlıklar, structured data, hreflang, Core Web Vitals, AI crawler erişimi        |
| `locale-ready`                 | `/locale-ready`                 | Çok dillilik hazırlığını denetler ve düzeltir: locale dosyası eşitliği, hardcoded arayüz metni, çoğul biçimler, biçimlendirme, sağdan sola yerleşim        |
| `shell-script-craft`           | `/shell-script-craft`           | Linux için bash script'leri yazar, denetler ve sağlamlaştırır; yedekleme, izleme, log, kullanıcı ve servis işleri için 26 test edilmiş şablon sunar        |
| `container-craft`              | `/container-craft`              | Dockerfile, Compose dosyası ve .dockerignore'u denetler ve düzeltir; gerçek derleme ve başlatma ile doğrular                                               |
| `actions-workflow-writer`      | `/actions-workflow-writer`      | SHA ile sabitlenmiş action'lar, en az yetki ve actionlint doğrulamasıyla GitHub Actions workflow'ları üretir                                               |
| `repo-autopilot`               | `/repo-autopilot`               | GitHub depo otomasyonu kurar: AI inceleme ve triage, stale temizliği, yorum komutları, branch raporu ve koruması                                           |
| `analytics-kit`                | `/analytics-kit`                | Google Analytics 4 ile iki modda çalışır: `admin` Admin API ile hesap ve mülk ayarlarını değiştirir, `report` Data API ile rapor üretir                    |
| `mcp-plugin-wiring`            | `/mcp-plugin-wiring`            | Bir MCP sunucusunu Claude Code plugin'ine bağlar: transport ve credential yolunu seçer, config'i yazar, plugin'i doğrular, tool adlarını kontrol eder      |
| `plugin-hook-wiring`           | `/plugin-hook-wiring`           | Claude Code plugin'ine hook ekler: event ve handler tipini seçer, config ile betiği yazar, plugin'i doğrular, engelleyen hook'u headless oturumda kanıtlar |
| `rust-port-kit`                | `/rust-port-kit`                | Eski programı güvenli Rust crate'ine taşır: baseline, blueprint, legacy binary ile çıktı eşitliği kanıtı, isteğe bağlı PGO testi, ölçülmüş sonuç raporu    |
| `project-architect`            | `/project-architect`            | Doküman öncelikli planlama: SPECIFICATION, IMPLEMENTATION, TASKS, BRANDING ve tek seferlik PROMPT                                                          |
| `x-post-optimizer`             | `/x-post-optimizer`             | X gönderilerini erişim için yazar, inceler ve iyileştirir; paylaşım planı yapar ve bir X hesabının neden büyümediğini bulur                                |
| `fxtwitter-reader`             | `/fxtwitter-reader`             | Herkese açık X gönderilerini, flood'ları, X Article'ları ve profilleri FxTwitter API ile giriş yapmadan ve API key olmadan okur                            |
| `retro-web-2000`               | `/retro-web-2000`               | 1990'ların sonu ve 2000'lerin başındaki portal tarzında web arayüzü yapar veya inceler; erişilebilir ve mobil uyumlu bir temel kullanır                    |

### `bug-report` audit subcommand'leri

**İş akışı**

| Alt komut | Komut             | Açıklama                                                              |
|-----------|-------------------|-----------------------------------------------------------------------|
| `fix`     | `/bug-report fix` | Disiplinli tekil hata düzeltme iş akışı, commit ve rapor güncellemesi |

**Genel denetimler**

| Alt komut             | Komut                             | Açıklama                                                         |
|-----------------------|-----------------------------------|------------------------------------------------------------------|
| `api-audit`           | `/bug-report api-audit`           | API performans, dayanıklılık, sözleşme ve yaşam döngüsü denetimi |
| `cache-audit`         | `/bug-report cache-audit`         | Cache stratejisi, tutarlılık ve Redis/güvenlik denetimi          |
| `disaster-recovery`   | `/bug-report disaster-recovery`   | Felaket kurtarma ve iş sürekliliği hazırlık denetimi             |
| `error-review`        | `/bug-report error-review`        | Hata mesajı kalitesi, bilgi sızıntısı ve fallback denetimi       |
| `feature-flags-audit` | `/bug-report feature-flags-audit` | Feature flag hijyeni, rollout güvenliği ve deney denetimi        |
| `observability-audit` | `/bug-report observability-audit` | Loglama, metrik, tracing ve hata ayıklanabilirlik denetimi       |
| `queue-audit`         | `/bug-report queue-audit`         | Kuyruk, worker, retry ve DLQ dayanıklılık denetimi               |
| `tech-debt`           | `/bug-report tech-debt`           | Teknik borç, ölü kod tespiti ve test kalitesi denetimi           |
| `tenant-isolation`    | `/bug-report tenant-isolation`    | Çok kiracılı izolasyon ve tenantlar arası sızıntı denetimi       |
| `ai-code-audit`       | `/bug-report ai-code-audit`       | Yapay zeka üretimi kod tespiti, güvenlik ve kalite denetimi      |

**Güvenlik denetimleri (checklist tabanlı)**

| Alt komut              | Komut                              | Açıklama                                                                         |
|------------------------|------------------------------------|----------------------------------------------------------------------------------|
| `integration-security` | `/bug-report integration-security` | Üçüncü taraf entegrasyon, webhook, OAuth ve SSRF denetimi                        |
| `serialization-audit`  | `/bug-report serialization-audit`  | Serileştirme, parsing, XXE ve veri dönüşüm güvenlik denetimi                     |
| `session-audit`        | `/bug-report session-audit`        | Oturum yaşam döngüsü, JWT güvenlik taraması, cookie ve CSRF denetimi             |
| `upload-security`      | `/bug-report upload-security`      | Dosya yükleme doğrulama, depolama, medya işleme ve indirme güvenlik denetimi     |
| `business-logic`       | `/bug-report business-logic`       | İş mantığı açıkları, iş akışı atlatma, race condition ve ödeme güvenlik denetimi |

**Güvenlik taramaları (üç fazlı: keşif, toplu doğrulama, birleştirme)**

| Alt komut              | Komut                              | Açıklama                                                            |
|------------------------|------------------------------------|---------------------------------------------------------------------|
| `security-sweep`       | `/bug-report security-sweep`       | 28 güvenlik taramasını rolling 2-worker havuzuyla çalıştırır        |
| `sec-recon`            | `/bug-report sec-recon`            | Kod tabanı mimarisi ve güvenlik duruşu keşfi                        |
| `access-control`       | `/bug-report access-control`       | IDOR ve eksik kimlik doğrulama/yetkilendirme tespiti                |
| `sqli`                 | `/bug-report sqli`                 | SQL injection tespiti                                               |
| `xss`                  | `/bug-report xss`                  | Cross-site scripting tespiti                                        |
| `rce`                  | `/bug-report rce`                  | Uzaktan kod yürütme ve komut enjeksiyonu tespiti                    |
| `ssrf`                 | `/bug-report ssrf`                 | Sunucu taraflı istek sahteciliği tespiti                            |
| `ssti`                 | `/bug-report ssti`                 | Sunucu taraflı şablon enjeksiyonu tespiti                           |
| `path-traversal`       | `/bug-report path-traversal`       | Path traversal ve dizin geçişi tespiti                              |
| `graphql`              | `/bug-report graphql`              | GraphQL enjeksiyon ve kötüye kullanım tespiti                       |
| `hardcoded-secrets`    | `/bug-report hardcoded-secrets`    | Sabit kodlanmış API key'i, token ve şifre tespiti                   |
| `cors`                 | `/bug-report cors`                 | CORS yanlış yapılandırma ve cross-origin saldırı tespiti            |
| `open-redirect`        | `/bug-report open-redirect`        | Açık yönlendirme ve URL manipülasyonu tespiti                       |
| `nosqli`               | `/bug-report nosqli`               | NoSQL injection (MongoDB, Redis, Elasticsearch) tespiti             |
| `dependency-audit`     | `/bug-report dependency-audit`     | Tedarik zinciri güvenliği, CVE ve typosquatting denetimi            |
| `data-exposure`        | `/bug-report data-exposure`        | Log, hata ve API yanıtlarında hassas veri sızıntısı                 |
| `crypto`               | `/bug-report crypto`               | Zayıf şifreleme algoritması ve sabit key tespiti                    |
| `ci-cd`                | `/bug-report ci-cd`                | CI/CD pipeline güvenliği (GitHub Actions, GitLab CI)                |
| `docker`               | `/bug-report docker`               | Konteyner güvenliği (Dockerfile, docker-compose)                    |
| `rate-limiting`        | `/bug-report rate-limiting`        | Hız sınırlama ve brute force koruması denetimi                      |
| `websocket`            | `/bug-report websocket`            | WebSocket güvenliği (origin, auth, mesaj enjeksiyonu)               |
| `header-injection`     | `/bug-report header-injection`     | HTTP header enjeksiyonu ve CRLF tespiti                             |
| `clickjacking`         | `/bug-report clickjacking`         | Clickjacking koruması (X-Frame-Options, CSP)                        |
| `mass-assignment`      | `/bug-report mass-assignment`      | Toplu atama ve parametre kirlenmesi tespiti                         |
| `ldap`                 | `/bug-report ldap`                 | LDAP enjeksiyonu tespiti                                            |
| `privilege-escalation` | `/bug-report privilege-escalation` | Rol yükseltme, sahte rol claim ve korumasız admin route tespiti     |
| `race-condition`       | `/bug-report race-condition`       | Paylaşılan durum üzerinde race condition ve TOCTOU tespiti          |
| `iac`                  | `/bug-report iac`                  | Terraform, Kubernetes, Helm ve cloud template yanlış yapılandırması |
| `local-ipc`            | `/bug-report local-ipc`            | Masaüstü ve mobil IPC, webview bridge ve deep link güvenliği        |

## Dizin Yapısı

```
cli-tweaks/
  .claude-plugin/    <-- Plugin ve marketplace manifest dosyaları
  skills/            <-- Her skill için bir dizin
```

## Kurulum

Plugin'i kurun veya skill'leri kopyalayın, ikisini birlikte yapmayın. İkisi birlikte olursa her skill iki kez yüklenir.

### Plugin: bilgisayarınızdaki Claude Code

```
/plugin marketplace add KilimcininKorOglu/cli-tweaks
/plugin install cli-tweaks@cli-tweaks
```

### Plugin: bulut oturumları

Bulut oturumları bilgisayarınızda kurulu plugin'leri değil, claude.ai hesabınızdaki plugin'leri yükler.

1. [claude.ai/customize/plugins](https://claude.ai/customize/plugins) sayfasını açın.
2. **Add**, ardından **Add marketplace** seçeneğini seçin ve `KilimcininKorOglu/cli-tweaks` yazın.
3. Bu marketplace'ten `cli-tweaks` plugin'ini ekleyin.
4. Yeni bir bulut oturumu başlatın.

Aynı hesapla giriş yaptığınızda bilgisayarınızdaki Claude Code da claude.ai hesabınızdaki plugin'leri indirir.

### Plugin komut adları

Plugin ile gelen skill'in adı plugin adıyla başlar: yukarıdaki tablolarda `/bug-report` olan komut `/cli-tweaks:bug-report` olur.

### Plugin güncellemeleri

Claude Code içinden eklediğiniz marketplace'te otomatik güncelleme varsayılan olarak kapalıdır. Açmak için `/plugin` komutunu çalıştırın, **Marketplaces** sekmesinde `cli-tweaks` marketplace'ini seçin ve auto-update seçeneğini açın.

Elle güncellemek için terminalde şu komutları, ardından açık oturumda `/reload-plugins` komutunu çalıştırın:

```bash
claude plugin marketplace update cli-tweaks
claude plugin update cli-tweaks@cli-tweaks
```

claude.ai üzerinden eklediğiniz marketplace'te otomatik güncelleme varsayılan olarak açıktır.

### Skill'leri kopyalama (degit)

Tüm repoyu klonlamaya gerek yok. [degit](https://github.com/Rich-Harris/degit) yalnızca ihtiyacınız olan dosyaları kopyalar.

```bash
npx degit KilimcininKorOglu/cli-tweaks/skills /tmp/cli-tweaks-skills
cp -r /tmp/cli-tweaks-skills/* ~/.claude/skills/
rm -rf /tmp/cli-tweaks-skills
```

### Skill'leri kopyalama (git clone)

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
cd cli-tweaks

cp -r skills/* ~/.claude/skills/
```

### Seçmeli Kurulum

Yalnızca ihtiyacınız olan skill dizinlerini kopyalayın, örneğin:

```bash
cp -r skills/bug-report ~/.claude/skills/
```

## Lisans

MIT

`project-architect` skill'i ersin'in üçüncü taraf çalışmasıdır ([ersinkoc/project-architect](https://github.com/ersinkoc/project-architect)) ve kendi MIT lisansıyla dağıtılır. Lisans metninin tamamı skill ile birlikte `project-architect/LICENSE.txt` olarak gelir.
