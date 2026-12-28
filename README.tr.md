# cli-tweaks

[English](README.md)

Claude Code, OpenAI Codex, OpenCode ve Google Antigravity için 43 skill: planlama, kod kontrolü, performans, web, mobil, CI ve daha fazlası.

## Claude Code

Claude Code içinde şu komutları çalıştırın:

```
/plugin marketplace add KilimcininKorOglu/cli-tweaks
/plugin install cli-tweaks@cli-tweaks
```

Ardından skill'i plugin ön ekiyle çağırın, örneğin `/cli-tweaks:bug-report`.

### Bulut oturumları

Bulut oturumları claude.ai hesabınızdaki plugin'leri yükler. [claude.ai/customize/plugins](https://claude.ai/customize/plugins) sayfasını açın, **Add > Add marketplace** seçeneğini seçin, `KilimcininKorOglu/cli-tweaks` yazın ve `cli-tweaks` plugin'ini ekleyin. Aynı hesabı kullandığınızda plugin bilgisayarınızdaki Claude Code'a da yüklenir.

### Güncelleme

Otomatik güncelleme, marketplace'i Claude Code içinden eklediğinizde kapalı, claude.ai üzerinden eklediğinizde açıktır. Açmak için `/plugin` komutunu çalıştırın, **Marketplaces** sekmesinde `cli-tweaks` marketplace'ini seçin ve auto-update seçeneğini açın.

Elle güncellemek için terminalde şu komutları, ardından Claude Code içinde `/reload-plugins` komutunu çalıştırın:

```bash
claude plugin marketplace update cli-tweaks
claude plugin update cli-tweaks@cli-tweaks
```

### Tek tek skill kurma

Yalnızca bazı skill'leri kullanmak için plugin'i kurmak yerine onları kopyalayın. Kopyalanan skill ön ek almaz: `/bug-report`.

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
mkdir -p ~/.claude/skills
cp -r cli-tweaks/skills/bug-report ~/.claude/skills/
```

İki yöntemi birlikte kullanmayın, çünkü kopyalanan her skill iki kez yüklenir.

## Codex

Terminalde şu komutları çalıştırın:

```bash
codex plugin marketplace add KilimcininKorOglu/cli-tweaks
codex plugin add cli-tweaks@cli-tweaks
```

Yeni bir oturum başlatın ve skill'i `$` işareti ve plugin ön ekiyle çağırın, örneğin `$cli-tweaks:bug-report`.

Güncellemek için `codex plugin marketplace upgrade cli-tweaks` komutunu çalıştırın. Plugin'i kaldırmak için `codex plugin remove cli-tweaks@cli-tweaks` komutunu çalıştırın.

## OpenCode

Terminalde şu komutu çalıştırın:

```bash
opencode plugin add 'github:KilimcininKorOglu/cli-tweaks#opencode'
```

Ardından skill'i `@` işareti ve plugin ön ekiyle çağırın, örneğin `@cli-tweaks:bug-report`.

OpenCode plugin'i her açılışta ve 24 saatte bir kendisi günceller. Hemen güncellemek için `opencode plugin update` komutunu çalıştırın. Plugin'i kaldırmak için `opencode plugin remove 'github:KilimcininKorOglu/cli-tweaks#opencode'` komutunu çalıştırın.

## Antigravity

Terminalde şu komutu çalıştırın:

```bash
agy plugin install https://github.com/KilimcininKorOglu/cli-tweaks
```

Antigravity CLI ve masaüstü uygulaması aynı plugin klasörünü kullanır, bu yüzden tek kurulum ikisi için de yeterlidir. Yeni bir konuşma başlatın ve skill'i plugin ön ekiyle çağırın, örneğin `/cli-tweaks:bug-report`.

Güncellemek için aynı komutu yeniden çalıştırın. Komut, kurulu kopyayı yenisiyle değiştirir. Plugin'i kaldırmak için `agy plugin uninstall cli-tweaks` komutunu çalıştırın.

## Diğer agent'lar

| Agent | Kurulum                                                                                                                               | Güncelleme                                  |
|-------|---------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| Devin | `devin plugins install KilimcininKorOglu/cli-tweaks`                                                                                  | `devin plugins update cli-tweaks`           |
| Droid | `droid plugin marketplace add https://github.com/KilimcininKorOglu/cli-tweaks`, ardından `droid plugin install cli-tweaks@cli-tweaks` | `droid plugin update cli-tweaks@cli-tweaks` |
| Grok  | `grok plugin install KilimcininKorOglu/cli-tweaks`                                                                                    | `grok plugin update`                        |
| Pi    | `pi install git:github.com/KilimcininKorOglu/cli-tweaks`                                                                              | `pi update`                                 |

## Skill'ler

### Planlama

| Skill        | Ne yapar                                                       |
|--------------|----------------------------------------------------------------|
| `task-plan`  | PRD'yi özelliklere ayırır ve adım adım uygular                 |
| `goal-prep`  | Serbest bir isteği doğrulanabilir bir `/goal` koşuluna çevirir |
| `handoff`    | Yeni bir oturumun işe devam edebilmesi için devir metni yazar  |
| `initialize` | Kod tabanını tarar ve `AGENTS.md` yazar                        |

### Kod kontrolü

| Skill          | Ne yapar                                                               |
|----------------|------------------------------------------------------------------------|
| `bug-report`   | Hataları ve güvenlik açıklarını bulur, `BUG-REPORT.md` dosyasına yazar |
| `check-golang` | Go: govulncheck, gosec, golangci-lint, modernize                       |
| `check-js`     | JavaScript ve TypeScript: paket audit, Semgrep, ESLint, knip           |
| `check-kotlin` | Kotlin: dependency-check, Semgrep, detekt, ktlint                      |
| `check-php`    | PHP: composer audit, Progpilot, Semgrep, PHPStan, Rector, PHPMD        |
| `check-python` | Python: pip-audit, bandit, Semgrep, ruff, ayarlıysa mypy               |
| `check-rust`   | Rust: cargo-audit, cargo-deny, clippy, edition kontrolü                |
| `check-swift`  | Swift: dependency-check, Semgrep, SwiftLint, swift-format              |

Her `check-*` skill'i sonuçları önem sırasına göre tek raporda birleştirir.

### Performans ve veri

| Skill                | Ne yapar                                                                              |
|----------------------|---------------------------------------------------------------------------------------|
| `go-time-int64`      | Sık kullanılan Go struct'larında `time.Time` yerine `int64` koyarak bellek kazandırır |
| `rust-mem-layout`    | Bellekte çok sayıda tutulan Rust struct'larının bellek kullanımını azaltır            |
| `rust-port-kit`      | Eski bir programı Rust'a taşır ve çıktının aynı olduğunu kanıtlar                     |
| `pg-fair-queue`      | Her tenant'a adil davranan bir Postgres görev kuyruğu tasarlar                        |
| `pg-insert-perf`     | Postgres insert'lerini batch veya COPY ile hızlandırır                                |
| `pg-payload-offload` | Büyük ve az okunan Postgres verilerini object storage'a taşır                         |

### Web ve mobil

| Skill             | Ne yapar                                                             |
|-------------------|----------------------------------------------------------------------|
| `frontend-design` | Web arayüzü yapar, 28 tasarım sisteminden oluşan bir katalog sunar   |
| `retro-web-2000`  | 2000'lerin başındaki portal tarzında web arayüzü yapar               |
| `threejs-studio`  | three.js ile sahne, video ve oyun yapar, kareleri kontrol eder       |
| `seo-audit-fix`   | Siteyi web araması ve yapay zeka yanıtları için denetler ve düzeltir |
| `locale-ready`    | Eksik çevirileri ve koda gömülü metinleri bulur ve düzeltir          |
| `http-cache`      | ETag ve Cache-Control ile cache ekler                                |
| `analytics-kit`   | Google Analytics 4 ayarlarını yönetir ve rapor hazırlar              |
| `add-log`         | Merkezi request, audit ve uygulama log'ları ekler                    |
| `audit-replay`    | Kullanıcı eylemlerini izler ve rrweb ile oturum kaydı ekler          |
| `ios-uikit`       | Programatik UIKit arayüzleri geliştirir                              |
| `ios-simulator`   | iOS simülatörünü script'lerle yönetir                                |

### Git, CI ve sunucu

| Skill                          | Ne yapar                                                                       |
|--------------------------------|--------------------------------------------------------------------------------|
| `actions-workflow-writer`      | Action sürümleri sabitlenmiş GitHub Actions workflow'ları yazar                |
| `repo-autopilot`               | AI inceleme, triage, eski kayıt temizliği ve branch koruması kurar             |
| `redate-commits`               | Seçilen aralıktaki commit tarihlerini değiştirir                               |
| `version-update-skill-creator` | Projenize özel bir sürüm güncelleme skill'i oluşturur                          |
| `container-craft`              | Dockerfile ve Compose dosyalarını gerçek bir build ile denetler ve düzeltir    |
| `shell-script-craft`           | Linux sunucuları için bash script'leri yazar ve inceler, hazır şablonlar sunar |

### Yazı ve araştırma

| Skill                  | Ne yapar                                                              |
|------------------------|-----------------------------------------------------------------------|
| `release-notes-writer` | Bir git aralığını kullanıcılar için changelog'a çevirir               |
| `mermaid-author`       | Mermaid diyagramları yazar ve hatasız ayrıştırıldıklarını doğrular    |
| `draft-to-article`     | Taslağı X Articles, LinkedIn, Medium veya Substack için biçimlendirir |
| `x-post-optimizer`     | X gönderilerini daha çok kişiye ulaşacak şekilde yazar ve iyileştirir |
| `fxtwitter-reader`     | Herkese açık X gönderilerini ve profilleri giriş yapmadan okur        |
| `ask-gemini`           | Gemini'ye soru sorar, dosya açtırır, görsel çizdirir                  |

### Claude Code plugin'leri

| Skill                | Ne yapar                                              |
|----------------------|-------------------------------------------------------|
| `mcp-plugin-wiring`  | Bir plugin'e MCP sunucusu bağlar ve ayarları doğrular |
| `plugin-hook-wiring` | Bir plugin'e hook ekler ve test eder                  |

## bug-report alt komutları

Alt komut yazmazsanız `bug-report` genel hata analizi yapar. Belirli bir konuyu kontrol etmek için alt komut ekleyin, örneğin `/cli-tweaks:bug-report sqli`.

Genel analiz ve `security-sweep`, projede konusu bulunmayan taramaları atlar, örneğin GraphQL kullanmayan bir projede `graphql` taramasını. Atlanan her taramayı gerekçesiyle `BUG-REPORT.md` dosyasına yazar. Bütün taramaları çalıştırmak için `--all` ekleyin.

| Amaç                        | Alt komutlar                                                                                                                                                                   |
|-----------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Rapordaki hataları düzeltme | `fix`                                                                                                                                                                          |
| Dayanıklılık ve kalite      | `api-audit`, `cache-audit`, `disaster-recovery`, `error-review`, `feature-flags-audit`, `observability-audit`, `queue-audit`, `tech-debt`, `tenant-isolation`, `ai-code-audit` |
| Güvenlik denetimleri        | `integration-security`, `serialization-audit`, `session-audit`, `upload-security`, `business-logic`                                                                            |
| Bütün güvenlik taramaları   | `security-sweep`                                                                                                                                                               |
| Injection                   | `sqli`, `nosqli`, `xss`, `rce`, `ssrf`, `ssti`, `ldap`, `graphql`, `header-injection`, `path-traversal`                                                                        |
| Erişim ve veri              | `access-control`, `privilege-escalation`, `mass-assignment`, `race-condition`, `rate-limiting`, `hardcoded-secrets`, `data-exposure`, `crypto`                                 |
| Tarayıcı ve istemciler      | `cors`, `clickjacking`, `open-redirect`, `websocket`, `local-ipc`                                                                                                              |
| Altyapı                     | `sec-recon`, `dependency-audit`, `ci-cd`, `docker`, `iac`                                                                                                                      |

## Lisans

MIT
