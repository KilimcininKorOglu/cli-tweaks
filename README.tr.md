# cli-tweaks

[English](README.md)

cli-tweaks, yapay zeka kodlama agent'ları için 43 skill içeren bir plugin'dir. Skill'ler hataları ve güvenlik açıklarını bulur, yedi dilde kod kontrolü yapar, veritabanlarını hızlandırır, web ve mobil arayüzler geliştirir, CI kurar ve doküman yazar.

Plugin; Claude Code, OpenAI Codex, OpenCode, Google Antigravity, Devin, Droid, Grok, Pi ve WrongStack ile çalışır.

- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [Skill'ler](#skilller)
- [bug-report alt komutları](#bug-report-alt-komutları)
- [Gereksinimler ve veriler](#gereksinimler-ve-veriler)
- [Destek](#destek)
- [Lisans](#lisans)

## Kurulum

### Claude Code

Claude Code içinde şu komutları çalıştırın:

```
/plugin marketplace add KilimcininKorOglu/cli-tweaks
/plugin install cli-tweaks@cli-tweaks
```

**Güncelleme:** Otomatik güncelleme başlangıçta kapalıdır. Açmak için `/plugin` komutunu çalıştırın, **Marketplaces** sekmesinde `cli-tweaks` marketplace'ini seçin ve auto-update seçeneğini açın. Elle güncellemek için terminalde şu komutları, ardından Claude Code içinde `/reload-plugins` komutunu çalıştırın:

```bash
claude plugin marketplace update cli-tweaks
claude plugin update cli-tweaks@cli-tweaks
```

**Bulut oturumları:** Bulut oturumları claude.ai hesabınızdaki plugin'leri yükler. [claude.ai/customize/plugins](https://claude.ai/customize/plugins) sayfasını açın, **Add > Add marketplace** seçeneğini seçin, `KilimcininKorOglu/cli-tweaks` yazın ve `cli-tweaks` plugin'ini ekleyin. Otomatik güncelleme burada açıktır. Aynı hesabı kullandığınızda plugin bilgisayarınızdaki Claude Code'a da yüklenir.

### Codex

Terminalde şu komutları çalıştırın, ardından yeni bir oturum başlatın:

```bash
codex plugin marketplace add KilimcininKorOglu/cli-tweaks
codex plugin add cli-tweaks@cli-tweaks
```

**Güncelleme:** `codex plugin marketplace upgrade cli-tweaks`

**Kaldırma:** `codex plugin remove cli-tweaks@cli-tweaks`

### OpenCode

Terminalde şu komutu çalıştırın. Komuttaki `#opencode` bölümü zorunludur.

```bash
opencode plugin add 'github:KilimcininKorOglu/cli-tweaks#opencode'
```

**Güncelleme:** OpenCode plugin'i her açılışta ve 24 saatte bir kendisi günceller. Hemen güncellemek için `opencode plugin update` komutunu çalıştırın.

**Kaldırma:** `opencode plugin remove 'github:KilimcininKorOglu/cli-tweaks#opencode'`

### Antigravity

Terminalde şu komutu çalıştırın, ardından yeni bir konuşma başlatın. Tek kurulum hem CLI hem masaüstü uygulaması için yeterlidir.

```bash
agy plugin install https://github.com/KilimcininKorOglu/cli-tweaks
```

**Güncelleme:** Aynı komutu yeniden çalıştırın. Komut, kurulu kopyayı yenisiyle değiştirir.

**Kaldırma:** `agy plugin uninstall cli-tweaks`

### Diğer agent'lar

WrongStack komutlarını bir WrongStack oturumunda, diğerlerini terminalde çalıştırın.

| Agent      | Kurulum                                                                                                                               | Güncelleme                                                                                         |
|------------|---------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| Devin      | `devin plugins install KilimcininKorOglu/cli-tweaks`                                                                                  | `devin plugins update cli-tweaks`                                                                  |
| Droid      | `droid plugin marketplace add https://github.com/KilimcininKorOglu/cli-tweaks`, ardından `droid plugin install cli-tweaks@cli-tweaks` | `droid plugin marketplace update cli-tweaks`, ardından `droid plugin update cli-tweaks@cli-tweaks` |
| Grok       | `grok plugin install KilimcininKorOglu/cli-tweaks`                                                                                    | `grok plugin update cli-tweaks`                                                                    |
| Pi         | `pi install git:github.com/KilimcininKorOglu/cli-tweaks`                                                                              | `pi update git:github.com/KilimcininKorOglu/cli-tweaks`                                            |
| WrongStack | `/skill-install KilimcininKorOglu/cli-tweaks --global`                                                                                | `/skill-update --global`                                                                           |

### Tek tek skill kurma

Claude Code'da yalnızca bazı skill'leri kullanmak için plugin'i kurmak yerine onları kopyalayın. İki yöntemi birlikte kullanmayın, çünkü kopyalanan her skill iki kez yüklenir.

```bash
git clone https://github.com/KilimcininKorOglu/cli-tweaks.git
mkdir -p ~/.claude/skills
cp -r cli-tweaks/skills/bug-report ~/.claude/skills/
```

## Kullanım

Skill'i plugin ön eki ve adıyla çağırın:

| Agent                    | Örnek                    |
|--------------------------|--------------------------|
| Claude Code, Antigravity | `/cli-tweaks:bug-report` |
| Codex                    | `$cli-tweaks:bug-report` |
| OpenCode                 | `@cli-tweaks:bug-report` |
| Kopyalanan tek skill     | `/bug-report`            |

Argümanları addan sonra yazın:

```
/cli-tweaks:check-golang fix
/cli-tweaks:bug-report security-sweep
/cli-tweaks:mermaid-author sequence bu projenin giriş akışı
```

**Tarama ve düzeltme:** Birçok skill'in `scan` ve `fix` modu vardır. `scan` yalnızca rapor verir, `fix` dosyalarınızı değiştirir. `check-*` skill'leri varsayılan olarak tarama yapar ve bir düzeltmeyi uygulamadan önce onay ister.

**Otomatik başlatma:** Skill'lerin çoğu yalnızca siz çağırdığınızda çalışır, çünkü araç kurar, çok sayıda dosya yazar veya uzak bir servisi değiştirir. Şu 17 skill'i, isteğiniz gerektirdiğinde agent da başlatabilir: `ask-gemini`, `container-craft`, `fxtwitter-reader`, `go-time-int64`, `handoff`, `http-cache`, `locale-ready`, `mermaid-author`, `pg-fair-queue`, `pg-insert-perf`, `pg-payload-offload`, `release-notes-writer`, `rust-mem-layout`, `seo-audit-fix`, `shell-script-craft`, `threejs-studio` ve `x-post-optimizer`.

## Skill'ler

### Planlama

| Skill        | Ne yapar                                                                          |
|--------------|-----------------------------------------------------------------------------------|
| `task-plan`  | PRD'yi veya teknik dokümanı özelliklere ve görevlere ayırır, sırayla uygular      |
| `goal-prep`  | Serbest bir isteği doğrulanabilir bir Claude Code `/goal` koşuluna çevirir        |
| `handoff`    | Yeni bir oturumun işe devam edebilmesi için devir metni yazar                     |
| `initialize` | Kod tabanını tarar ve agent'ların ortak talimat dosyası olan `AGENTS.md`'yi yazar |

### Kod kontrolü

| Skill          | Ne yapar                                                                                  |
|----------------|-------------------------------------------------------------------------------------------|
| `bug-report`   | Hataları, güvenlik açıklarını ve teknik borcu bulur, `BUG-REPORT.md` dosyasına yazar      |
| `check-golang` | Go: govulncheck, gosec, golangci-lint, modernize, gocyclo                                 |
| `check-js`     | JavaScript ve TypeScript: paket audit, Semgrep, ESLint, knip                              |
| `check-kotlin` | Gradle kullanan Kotlin: dependency-check, Semgrep, detekt, ktlint, istenirse Android Lint |
| `check-php`    | PHP: composer audit, Progpilot, Semgrep, PHPStan, Rector, PHPMD                           |
| `check-python` | Python: pip-audit, bandit, Semgrep, ruff, projede ayarlıysa mypy                          |
| `check-rust`   | Rust: cargo-audit, cargo-deny, clippy, edition kontrolü, lizard                           |
| `check-swift`  | Swift: dependency-check, Semgrep, SwiftLint, swift-format                                 |

Her `check-*` skill'i eksik araçları kurar, ardından bütün sonuçları önem sırasına göre tek raporda birleştirir ve nasıl düzeltileceğini yazar.

### Performans ve veri

| Skill                | Ne yapar                                                                                         |
|----------------------|--------------------------------------------------------------------------------------------------|
| `go-time-int64`      | Bellek israf eden Go `time.Time` alanlarını bulur ve `int64` türüne çevirir                      |
| `rust-mem-layout`    | Bellekte çok sayıda tutulan Rust veri yapılarının bellek kullanımını azaltır                     |
| `rust-port-kit`      | Eski bir programı Rust'a taşır ve çıktının aynı olduğunu kanıtlar                                |
| `pg-fair-queue`      | Yavaş veya adil olmayan Postgres görev kuyruklarını bulur, her tenant'a adil bir tasarım uygular |
| `pg-insert-perf`     | Yavaş Postgres yazma işlemlerini bulur, batch insert veya COPY ile hızlandırır                   |
| `pg-payload-offload` | Büyük ve az okunan Postgres verilerini bulur ve S3'e taşır                                       |

### Web ve mobil

| Skill             | Ne yapar                                                                                          |
|-------------------|---------------------------------------------------------------------------------------------------|
| `frontend-design` | 28 tasarım sistemlik katalogdan, bir URL'den veya kod tabanınızdan yola çıkarak web arayüzü yapar |
| `retro-web-2000`  | 2000'lerin başındaki portal tarzında, açık ve koyu temalı web arayüzü yapar                       |
| `threejs-studio`  | three.js ile sahne, video ve tarayıcı oyunu yapar, sonucu gerçek kareler üzerinde kontrol eder    |
| `seo-audit-fix`   | Siteyi web araması ve yapay zeka yanıtları için denetler ve düzeltir                              |
| `locale-ready`    | Eksik çevirileri ve koda gömülü metinleri bulur ve düzeltir                                       |
| `http-cache`      | HTTP cache kullanımını denetler; ETag, Cache-Control ve 304 yanıtları ekler                       |
| `analytics-kit`   | Google Analytics 4 ayarlarını yönetir ve rapor hazırlar                                           |
| `add-log`         | Merkezi request, audit ve uygulama log'ları ekler                                                 |
| `audit-replay`    | Kullanıcı eylemlerini audit log'da izler ve rrweb ile oturum kaydı ekler                          |
| `ios-uikit`       | Programatik UIKit arayüzleri geliştirir ve inceler                                                |
| `ios-simulator`   | iOS simülatörünü script'lerle yönetir: gezinme, build, test ve erişilebilirlik denetimi           |

### Git, CI ve sunucu

| Skill                          | Ne yapar                                                                                      |
|--------------------------------|-----------------------------------------------------------------------------------------------|
| `actions-workflow-writer`      | Action sürümleri sabitlenmiş GitHub Actions workflow'ları yazar ve doğrular                   |
| `repo-autopilot`               | GitHub'da AI inceleme, issue triage, eski kayıt temizliği ve branch koruması kurar            |
| `redate-commits`               | Git geçmişindeki commit tarihlerini seçilen tarih aralığına göre değiştirir                   |
| `version-update-skill-creator` | Projenize özel bir sürüm güncelleme skill'i oluşturur                                         |
| `container-craft`              | Dockerfile ve Compose dosyalarını denetler, düzeltir ve her düzeltmeyi bir build ile kanıtlar |
| `shell-script-craft`           | Linux sunucuları için bash script'leri yazar ve inceler, test edilmiş şablonlar sunar         |

### Yazı ve araştırma

| Skill                  | Ne yapar                                                                   |
|------------------------|----------------------------------------------------------------------------|
| `release-notes-writer` | Bir git aralığındaki commit'leri kullanıcılar için sürüm notlarına çevirir |
| `mermaid-author`       | Mermaid diyagramları yazar ve hatasız ayrıştırıldıklarını doğrular         |
| `draft-to-article`     | Taslağı X, LinkedIn, Medium veya Substack için makaleye çevirir            |
| `x-post-optimizer`     | X gönderilerini daha çok kişiye ulaşacak şekilde yazar ve iyileştirir      |
| `fxtwitter-reader`     | Herkese açık X gönderilerini, dizileri ve profilleri giriş yapmadan okur   |
| `ask-gemini`           | Gemini'ye soru sorar, dosya dinletir veya gösterir, görsel çizdirir        |

### Claude Code plugin'leri

| Skill                | Ne yapar                                                |
|----------------------|---------------------------------------------------------|
| `mcp-plugin-wiring`  | Bir plugin'e MCP sunucusu bağlar ve ayarları doğrular   |
| `plugin-hook-wiring` | Bir plugin'e hook ekler ve gerçek bir oturumda kanıtlar |

## bug-report alt komutları

`bug-report` skill'inin ne kadar tarama yapacağını seçin:

| Komut                                   | Ne çalıştırır                                            |
|-----------------------------------------|----------------------------------------------------------|
| `/cli-tweaks:bug-report`                | Tam denetim                                              |
| `/cli-tweaks:bug-report security-sweep` | Yalnızca güvenlik taramaları                             |
| `/cli-tweaks:bug-report sqli`           | Aşağıdaki tablodan tek bir alt komut                     |
| `/cli-tweaks:bug-report fix`            | Rapordaki hataları, her biri ayrı commit olarak düzeltir |

Tam denetim ve `security-sweep`, projede konusu bulunmayan taramaları atlar, örneğin GraphQL kullanmayan bir projede `graphql` taramasını. Atlanan her tarama gerekçesiyle `BUG-REPORT.md` dosyasına yazılır. Bütün taramaları çalıştırmak için `--all` ekleyin.

`fix` çoğu hatayı doğrudan düzeltir. Yalnızca veri silen, mimariyi değiştiren veya tasarım kararı gerektiren düzeltmeler için bir plan hazırlayıp onayınızı ister ve bu hataları en sona bırakır.

| Amaç                   | Alt komutlar                                                                                                                                                                   |
|------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Dayanıklılık ve kalite | `api-audit`, `cache-audit`, `disaster-recovery`, `error-review`, `feature-flags-audit`, `observability-audit`, `queue-audit`, `tech-debt`, `tenant-isolation`, `ai-code-audit` |
| Güvenlik denetimleri   | `integration-security`, `serialization-audit`, `session-audit`, `upload-security`, `business-logic`                                                                            |
| Injection              | `sqli`, `nosqli`, `xss`, `rce`, `ssrf`, `ssti`, `ldap`, `graphql`, `header-injection`, `path-traversal`                                                                        |
| Erişim ve veri         | `access-control`, `privilege-escalation`, `mass-assignment`, `race-condition`, `rate-limiting`, `hardcoded-secrets`, `data-exposure`, `crypto`                                 |
| Tarayıcı ve istemciler | `cors`, `clickjacking`, `open-redirect`, `websocket`, `local-ipc`                                                                                                              |
| Altyapı                | `sec-recon`, `dependency-audit`, `ci-cd`, `docker`, `iac`                                                                                                                      |

## Gereksinimler ve veriler

Plugin'in kendisi için yukarıdaki agent'lardan biri yeterlidir. Bazı skill'ler daha fazlasını ister:

- `check-js`, `check-kotlin` ve `check-swift` eksik araçları Homebrew ile kurar.
- `ios-simulator` için macOS ve Xcode gerekir.
- `threejs-studio` için Node.js ve Chrome veya Edge gerekir. Her indirmeden önce onay ister.
- `ask-gemini` için Antigravity CLI gerekir. Sorunuzu ve dosyayı Google'a gönderir.
- `fxtwitter-reader` gönderileri herkese açık FxTwitter API'si üzerinden okur.
- `analytics-kit` için Google Analytics 4 mülkünüze erişim gerekir.

## Destek

Sorun bildirmek veya skill önermek için [GitHub Issues](https://github.com/KilimcininKorOglu/cli-tweaks/issues) sayfasını kullanın.

## Lisans

[MIT](LICENSE). `threejs-studio` başka bir MIT projesine dayanır ve kendi [lisans metnini](skills/threejs-studio/LICENSE.txt) taşır.
