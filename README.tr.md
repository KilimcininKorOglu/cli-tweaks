# cli-tweaks

[English](README.md)

Factory Droid ve Claude Code için planlama otomasyonu, kalıcı bellek, akıllı commit ve daha fazlasını ekleyen hook ve skill koleksiyonu. Ana dizininize kopyalayın, hemen çalışmaya başlasın.

## İçerik

### Hook'lar

| Hook                   | Olay                          | Açıklama                                                                                                                                                                                                                                                                                                                                                                       |
|------------------------|-------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `session-start.py`     | SessionStart/compact          | Oturumun proje adını kilitler, global kullanıcı dosyalarını context'e enjekte eder                                                                                                                                                                                                                                                                                             |
| `save-plan.py`         | PreToolUse                    | Plan onay beklerken bildirim gönderir; Factory'de ayrıca planı diske kaydeder                                                                                                                                                                                                                                                                                                  |
| `notify-ask.py`        | PreToolUse                    | Soru cevap beklerken proje adıyla bildirim gönderir                                                                                                                                                                                                                                                                                                                            |
| `notify-stop.py`       | Stop/StopFailure              | Turn bittiğinde son mesajdan veya hatadan tek satırlık alıntıyla bildirim gönderir                                                                                                                                                                                                                                                                                             |
| `memory-reinject.py`   | UserPromptSubmit              | Her 15. prompt'ta global talimat dosyalarını tekrar enjekte ederek context kaybını önler                                                                                                                                                                                                                                                                                       |
| `compact-reinject.py`  | SessionStart:compact          | Context sıkıştırmasından sonra talimat dosyalarını (argv ile) tekrar enjekte eder                                                                                                                                                                                                                                                                                              |
| `git-protect.py`       | PreToolUse (Bash, Write/Edit) | Global gitignore'da yazan bir path'in git'e girmesini engeller: `--force` ile bile `git add`, içeriği ispatlanamayan operand (`.`, `-A`, glob, dizin, değişken), `git update-index --add`, `git -c core.excludesfile=`, korumalı path'te `git commit`/`git mv`, `~/.gitignore_global`'in Bash, Write veya Edit ile değişmesi ve `.gitignore`'a Bash ile `!` negation yazılması |
| `bash-search-guard.py` | PreToolUse (Bash)             | Dosya okuyan shell aramasını (`grep`, `sed`, `rg`, `ack`, `ag`, `git grep`) ve shell ile dosya dökümünü (`cat`, `head`, `tail`, `nl`, `more`, `less`, `bat`) engeller, ripwire MCP'ye ve Read tool'una yönlendirir; pipe ile filtreleme, redirect ve `tail -f` serbest kalır                                                                                                   |
| `notify.py`            | (yardımcı modül)              | Platformlar arası masaüstü bildirimleri (macOS, Linux, Windows)                                                                                                                                                                                                                                                                                                                |
| `instructions.py`      | (yardımcı modül)              | `settings.json` içindeki `globalInjectFiles` listesini okur ve bu talimat dosyalarını yükler                                                                                                                                                                                                                                                                                   |
| `project.py`           | (yardımcı modül)              | Oturumun proje adını, session lock'unu ve yeniden enjeksiyon sayacını çözer                                                                                                                                                                                                                                                                                                    |

`memory-save.py` artık bu repoda değil. Bellek sistemi
[claude-code-mods](https://github.com/KilimcininKorOglu/claude-code-mods)
reposundaki `memory-save` plugin'ine taşındı: MEMORY.md'yi oturum başında,
resume'da, `/clear` ve compaction sonrasında yükler; turn'ün öğrendiklerini
`Stop` olayını bloklamadan arka planda kaydeder. Buradaki hook'lar bu nedenle
proje belleğini artık enjekte etmez ve kaydetmez.

### Skill'ler

| Skill                          | Komut                           | Açıklama                                                                                                                                                   |
|--------------------------------|---------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `commit`                       | `/commit`                       | Repo stilini taklit eden conventional commit'ler                                                                                                           |
| `task-plan`                    | `/task-plan`                    | PRD'yi özelliklere ayırma ve otonom yürütme                                                                                                                |
| `bug-report`                   | `/bug-report`                   | Genel hata analizi ve `BUG-REPORT.md` yazan odaklı audit subcommand'leri                                                                                   |
| `initialize` / `init-claude`   | `/initialize`, `/init-claude`   | Kod tabanını tarayarak AGENTS.md (Claude) veya CLAUDE.md (Factory) oluşturur                                                                               |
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

#### `bug-report` audit subcommand'leri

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
  factory/           <-- Factory Droid (~/.factory/ içine kopyalayın)
    hooks/
    skills/
    settings.json.example
  claude/            <-- Claude Code (~/.claude/ içine kopyalayın)
    hooks/
    skills/
    settings.json.example
  tests/git-protect/        <-- git-protect.py için davranış testleri
  Makefile                  <-- make test, make lint
  SOUL.md.template          <-- Özel persona şablonu
```

## Kurulum

### Hızlı Kurulum (degit)

Tüm repoyu klonlamaya gerek yok. [degit](https://github.com/Rich-Harris/degit) yalnızca ihtiyacınız olan dosyaları kopyalar.

**Sıfırdan kurulum** (mevcut yapılandırma yok):

```bash
# Factory Droid
npx degit KilimcininKorOglu/cli-tweaks/factory ~/.factory

# Claude Code
npx degit KilimcininKorOglu/cli-tweaks/claude ~/.claude
```

**Mevcut kurulumla birleştirme**:

```bash
# Factory Droid
npx degit KilimcininKorOglu/cli-tweaks/factory/hooks /tmp/cli-tweaks-hooks
npx degit KilimcininKorOglu/cli-tweaks/factory/skills /tmp/cli-tweaks-skills
cp -r /tmp/cli-tweaks-hooks/* ~/.factory/hooks/
cp -r /tmp/cli-tweaks-skills/* ~/.factory/skills/
rm -rf /tmp/cli-tweaks-hooks /tmp/cli-tweaks-skills

# Claude Code
npx degit KilimcininKorOglu/cli-tweaks/claude/hooks /tmp/cli-tweaks-hooks
npx degit KilimcininKorOglu/cli-tweaks/claude/skills /tmp/cli-tweaks-skills
cp -r /tmp/cli-tweaks-hooks/* ~/.claude/hooks/
cp -r /tmp/cli-tweaks-skills/* ~/.claude/skills/
rm -rf /tmp/cli-tweaks-hooks /tmp/cli-tweaks-skills
```

### Alternatif: git clone

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
cd cli-tweaks

# Factory Droid
cp -r factory/hooks/* ~/.factory/hooks/
cp -r factory/skills/* ~/.factory/skills/

# Claude Code
cp -r claude/hooks/* ~/.claude/hooks/
cp -r claude/skills/* ~/.claude/skills/
```

### Hook Kaydı

Dosyaları kopyaladıktan sonra, hook tanımlarını `settings.json` dosyanıza birleştirin:

| Platform      | Kaynak                          | Hedef                      |
|---------------|---------------------------------|----------------------------|
| Factory Droid | `factory/settings.json.example` | `~/.factory/settings.json` |
| Claude Code   | `claude/settings.json.example`  | `~/.claude/settings.json`  |

Örnek dosyadaki `hooks` bölümünü mevcut ayarlarınıza kopyalayın veya örneği başlangıç noktası olarak kullanın.

### Seçmeli Kurulum

Yalnızca ihtiyacınız olanları seçin. Aşağıdaki örnekler `factory/` kullanır; Claude Code için `claude/` ile değiştirin.

```bash
# Yalnızca bildirim hook'ları (notify.py, ikisi için de gereklidir)
cp factory/hooks/save-plan.py ~/.factory/hooks/
cp factory/hooks/notify-ask.py ~/.factory/hooks/
cp factory/hooks/notify-stop.py ~/.factory/hooks/
cp factory/hooks/notify.py ~/.factory/hooks/

# Yalnızca talimat enjeksiyonu (belleğin kendisi memory-save mod'unda)
cp factory/hooks/session-start.py ~/.factory/hooks/
cp factory/hooks/memory-reinject.py ~/.factory/hooks/
cp factory/hooks/instructions.py ~/.factory/hooks/
cp factory/hooks/project.py ~/.factory/hooks/

# Yalnızca commit skill'i
cp -r factory/skills/commit ~/.factory/skills/
```

> **Not:** `save-plan.py`, `notify-ask.py` ve `notify-stop.py`, çalışma zamanında `notify.py`'yi import eder. Hangisini kopyalarsanız kopyalayın, `notify.py`'yi de birlikte alın.

Ardından ilgili hook kayıtlarını `settings.json` dosyanıza ekleyin.

## Nasıl Çalışır

### Plan Kaydetme

Ajanın yerleşik plan modunu kullanıp çıktığınızda (`ExitPlanMode` Claude Code'da, `ExitSpecMode` Factory Droid'de), `save-plan.py` hook'u bu olayı yakalar.

Her iki platform da hook'u `PreToolUse` olayına kaydeder. Bu olay, onay istemi sizi beklemeye başlamadan **önce** çalışır. Bildirimin işe yaradığı an tam olarak budur: plan ekrandadır ve cevabınızı bekler. `PostToolUse` ise ancak siz cevap verdikten sonra çalışırdı, yani bildirim için çok geç olurdu. Bildirim proje adını gösterir, böylece birden fazla oturum açıkken hangisinin sizi beklediğini ayırt edebilirsiniz.

Hook aracı asla bloke etmez: çıkış kodu 0 verir ve stdout'a hiçbir şey yazmaz, onay istemi etkilenmez.

Factory Droid'de hook ayrıca plan içeriğini `~/.factory/plans/<proje>/` dizinine yazar. Artık onaydan önce çalıştığı için, planı onaylasanız da onaylamasanız da arşivlenir. Claude Code'da tool hook'a plan içeriği vermez, bu yüzden yalnızca bildirim gönderilir.

### Otomatik Bellek

Bellek sistemi, ajana oturumlar arası kalıcı ve projeye özel bir bellek sağlar. Bellek, ortak bir konumda (`~/.cli-tweaks/memory/`) saklanır, böylece Factory Droid ve Claude Code aynı bilgi tabanına erişebilir:

- MEMORY.md'yi okumak ve yazmak [claude-code-mods](https://github.com/KilimcininKorOglu/claude-code-mods) reposundaki `memory-save` plugin'inin işidir. Dosyayı oturum başında, resume'da, `/clear` ve compaction sonrasında yükler; turn'ün öğrendiklerini `Stop` olayını bloklamadan turn sonrasında kaydeder
- `session-start.py`, buradaki her projeye özel hook'un okuduğu session project-name lock'unu yazar, böylece cwd değişse de proje aynı kalır
- Her 15. prompt'ta `memory-reinject.py`, global talimat dosyalarınızı (`~/.claude/CLAUDE.md` veya `~/.factory/AGENTS.md`) yeniden enjekte ederek uzun oturumlarda context kaybını önler
- Bellek dosyaları proje bazında ana indeks ve konu dosyalarıyla düzenlenir

### Sıkıştırma Sonrası Yeniden Enjeksiyon

Context window sıkıştırıldığında AGENTS.md veya CLAUDE.md talimatları kaybolur. Sıkıştırmadan sonra `compact-reinject.py` proje talimat dosyasını, `session-start.py` ise global talimat dosyalarını yeniden enjekte eder. Proje belleğini bu hook'lar değil, `memory-save` plugin'i yeniden yükler.

### Commit Skill'i

`/commit` skill'i, commit öncesi tam git context'ini toplar (status, diff, branch, son log), reponuzun mevcut commit stilini taklit eder, git güvenlik protokolünü uygular ve `--amend`, `--wip`, `--push`, `--all` gibi flag'leri destekler.

### Özel Persona (SOUL.md)

Ajanın sizinle nasıl iletişim kurduğunu şekillendiren özel bir persona tanımlayabilirsiniz. Yapılandırma dizininizde bir `SOUL.md` dosyası oluşturun ve `settings.json`'daki `globalInjectFiles` listesine ekleyin:

```json
{
  "globalInjectFiles": [
    "~/.factory/AGENTS.md",
    "~/.factory/SOUL.md"
  ]
}
```

`session-start.py` hook'u listelenen tüm dosyaları oturum başında ve context sıkıştırmasından sonra enjekte eder. `SOUL.md.template` dosyasında örnek bir "sert sevgi" personası bulunur -- kopyalayıp kendi tercihinize göre özelleştirin.

### Masaüstü Bildirimleri

Masaüstü bildirimleri `settings.json` dosyanızda özellik bazında yapılandırılır:

```json
{
  "hookNotifyPlanSave": true,
  "hookNotifyAskUser": true,
  "hookNotifyStop": true
}
```

- `hookNotifyPlanSave`: Plan onay beklerken bildirim (varsayılan: `false`)
- `hookNotifyAskUser`: Soru cevap beklerken bildirim (varsayılan: `false`)
- `hookNotifyStop`: Turn bittiğinde veya hatayla sonlandığında bildirim (varsayılan: `false`)

Her key JSON `true` olmalıdır. `"false"` metni dahil başka her değer özelliği kapalı bırakır ve stderr'e bildirilir.

### Güvenlik Hook'larını Kapatma

`git-protect.py` ve `bash-search-guard.py` varsayılan olarak açıktır. Birini kapatmak için `settings.json` dosyanızda ilgili key'i `false` yapın:

```json
{
  "hookProtectGitignore": false,
  "hookBlockBashSearch": false
}
```

- `hookProtectGitignore`: `git-protect.py` hook'unu açar veya kapatır (varsayılan: `true`)
- `hookBlockBashSearch`: `bash-search-guard.py` hook'unu açar veya kapatır (varsayılan: `true`)

Key yoksa hook açık kalır. JSON `true` veya `false` dışındaki her değer de hook'u açık bırakır ve stderr'e bildirilir.

## Gereksinimler

- Python 3.9+ (Factory Droid ve Claude Code hook'ları)
- [lizard](https://github.com/terryyin/lizard), yalnızca `make test` ve `make lint` için

## Geliştirme

`make test` complexity sınırını kontrol eder, her hook'u derler ve `git-protect.py` davranış testlerini hem Claude hem Factory kopyasına karşı çalıştırır. Her suite kendi global gitignore ve git config dosyası olan geçici bir ana dizinde çalışır. Bu yüzden kendi ayarlarınız sonucu etkilemez.

| Komut                                                                       | Ne yapar                                                                      |
|-----------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| `make test`                                                                 | `make lint` çalıştırır, sonra hook'ları derler ve bütün suite'leri çalıştırır |
| `make lint`                                                                 | Cyclomatic complexity değeri 10'u aşan bir fonksiyon varsa hata verir         |
| `python3 -I tests/git-protect/test_fix.py claude/hooks/git-protect.py`      | Tek bir suite'i tek bir hook kopyasına karşı çalıştırır                       |
| `python3 -I tests/git-protect/test_fix.py claude/hooks/git-protect.py case` | `test_fix.py` içindeki tek bir grubu çalıştırır                               |

Suite'ler `read_probe.py`, `test_fix.py` (`case`, `dironly`, `negation`, `symlink` ve `timeout` grupları) ve `test_anchor.py` dosyalarıdır. Diğer hook'ların suite'i yoktur.

## Platform Farklılıkları

| Özellik                    | Factory Droid    | Claude Code       |
|----------------------------|------------------|-------------------|
| Global yapılandırma dizini | `~/.factory/`    | `~/.claude/`      |
| Ortak veri dizini          | `~/.cli-tweaks/` | `~/.cli-tweaks/`  |
| Hook yapılandırma dosyası  | `settings.json`  | `settings.json`   |
| Hook çalışma ortamı        | Python shell     | Python shell      |
| Plan modu çıkış olayı      | `ExitSpecMode`   | `ExitPlanMode`    |
| Kullanıcı soru aracı       | `AskUser`        | `AskUserQuestion` |
| Yeniden enjeksiyon hedefi  | `AGENTS.md`      | `CLAUDE.md`       |
| Skill çağırma ön eki       | `/`              | `/`               |

## Lisans

MIT

`project-architect` skill'i ersin'in üçüncü taraf çalışmasıdır ([ersinkoc/project-architect](https://github.com/ersinkoc/project-architect)) ve kendi MIT lisansıyla dağıtılır. Lisans metninin tamamı skill ile birlikte `project-architect/LICENSE.txt` olarak gelir.
