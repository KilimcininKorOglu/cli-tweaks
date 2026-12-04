# Workflow templates

Complete workflows for the common use cases. Adapt each one to the project. Two kinds of placeholder appear in the templates, and none of them may stay in a delivered file:

- `@REF` after an action name stands for the pin that `SKILL.md` describes: the full commit SHA of the latest release, with the release tag as a trailing comment (`uses: actions/checkout@<sha> # <tag>`). Resolve every action before writing the file.
- `PYTHON_OLDEST` and `PYTHON_NEWEST` stand for the oldest and the newest supported Python line. Read the support table that `SKILL.md` names.

Every template follows the rules in `SKILL.md`: minimal `permissions`, a `timeout-minutes` on every job, no `${{ }}` expression of untrusted or secret data inside a `run:` or `script:` block, and `persist-credentials: false` on checkouts that never push.

## Node.js CI

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm

      - run: npm ci

      - run: npm run lint

      - run: npm run typecheck
        if: hashFiles('tsconfig.json') != ''

  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    strategy:
      fail-fast: false
      matrix:
        node-version: [lts/-1, lts/*]
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version: ${{ matrix.node-version }}
          cache: npm

      - run: npm ci

      - run: npm test

      - uses: codecov/codecov-action@REF
        if: matrix.node-version == 'lts/*'
        with:
          token: ${{ secrets.CODECOV_TOKEN }}
```

## Python CI

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-python@REF
        with:
          python-version-file: .python-version
          cache: pip

      - run: pip install ruff mypy

      - run: ruff check .

      - run: ruff format --check .

  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    strategy:
      fail-fast: false
      matrix:
        python-version: ['PYTHON_OLDEST', 'PYTHON_NEWEST']
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-python@REF
        with:
          python-version: ${{ matrix.python-version }}
          cache: pip

      - run: pip install -e ".[dev]"

      - run: pytest --cov --cov-report=xml

      - uses: codecov/codecov-action@REF
        if: matrix.python-version == 'PYTHON_NEWEST'
        with:
          token: ${{ secrets.CODECOV_TOKEN }}
```

## Go CI

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-go@REF
        with:
          go-version-file: go.mod

      - uses: golangci/golangci-lint-action@REF
        with:
          version: latest

  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-go@REF
        with:
          go-version-file: go.mod

      - run: go test -race -count=1 -coverprofile=coverage.out ./...

      - uses: codecov/codecov-action@REF
        with:
          files: coverage.out
          token: ${{ secrets.CODECOV_TOKEN }}

  build:
    needs: [lint, test]
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-go@REF
        with:
          go-version-file: go.mod

      - run: go build ./...
```

## Rust CI

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: dtolnay/rust-toolchain@REF
        with:
          toolchain: stable
          components: rustfmt, clippy

      - uses: actions/cache@REF
        with:
          path: |
            ~/.cargo/registry/index/
            ~/.cargo/registry/cache/
            target/
          key: ${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.lock') }}

      - run: cargo fmt --all -- --check

      - run: cargo clippy --all-targets -- -D warnings

  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: dtolnay/rust-toolchain@REF
        with:
          toolchain: stable

      - uses: actions/cache@REF
        with:
          path: |
            ~/.cargo/registry/index/
            ~/.cargo/registry/cache/
            target/
          key: ${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.lock') }}

      - run: cargo test --all
```

## Docker build and push

The pull request job only builds. The publish job holds the `packages: write` permission and never runs for a pull request.

```yaml
name: Docker

on:
  push:
    branches: [main]
    tags: ['v*']
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  build:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: docker/setup-buildx-action@REF

      - uses: docker/build-push-action@REF
        with:
          context: .
          push: false
          cache-from: type=gha

  publish:
    if: github.event_name != 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 30
    permissions:
      contents: read
      packages: write
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: docker/setup-qemu-action@REF

      - uses: docker/setup-buildx-action@REF

      - uses: docker/login-action@REF
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - uses: docker/metadata-action@REF
        id: meta
        with:
          images: ghcr.io/${{ github.repository }}
          tags: |
            type=ref,event=branch
            type=semver,pattern={{version}}
            type=semver,pattern={{major}}.{{minor}}
            type=sha

      - uses: docker/build-push-action@REF
        with:
          context: .
          platforms: linux/amd64,linux/arm64
          push: true
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

## Deploy to Vercel

Secrets and the branch name reach the script through `env`, never through `${{ }}` inside `run:`. The pull request comment reads the URL from the environment.

```yaml
name: Deploy

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      pull-requests: write
    environment:
      name: ${{ github.ref == 'refs/heads/main' && 'production' || 'preview' }}
      url: ${{ steps.deploy.outputs.url }}
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm

      - run: npm ci

      - run: npm test

      - name: Deploy to Vercel
        id: deploy
        env:
          VERCEL_TOKEN: ${{ secrets.VERCEL_TOKEN }}
          VERCEL_ORG_ID: ${{ secrets.VERCEL_ORG_ID }}
          VERCEL_PROJECT_ID: ${{ secrets.VERCEL_PROJECT_ID }}
          IS_PRODUCTION: ${{ github.ref == 'refs/heads/main' }}
        run: |
          set -euo pipefail
          npm install --global vercel
          if [ "$IS_PRODUCTION" = "true" ]; then
            vercel pull --yes --environment=production
            vercel build --prod
            url=$(vercel deploy --prebuilt --prod)
          else
            vercel pull --yes --environment=preview
            vercel build
            url=$(vercel deploy --prebuilt)
          fi
          echo "url=$url" >> "$GITHUB_OUTPUT"

      - name: Comment the preview URL
        if: github.event_name == 'pull_request'
        uses: actions/github-script@REF
        env:
          DEPLOY_URL: ${{ steps.deploy.outputs.url }}
        with:
          script: |
            await github.rest.issues.createComment({
              owner: context.repo.owner,
              repo: context.repo.repo,
              issue_number: context.issue.number,
              body: `Preview deployed: ${process.env.DEPLOY_URL}`
            })
```

## Deploy to AWS (ECS)

The workflow registers a new task definition revision that points at the image it just built, then deploys that revision.

```yaml
name: Deploy to AWS

on:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: deploy-production
  cancel-in-progress: false

jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment: production
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: aws-actions/configure-aws-credentials@REF
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}

      - uses: aws-actions/amazon-ecr-login@REF
        id: ecr

      - name: Build and push the image
        id: build
        env:
          REGISTRY: ${{ steps.ecr.outputs.registry }}
          ECR_REPOSITORY: ${{ vars.ECR_REPOSITORY }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          set -euo pipefail
          image="$REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG"
          docker build -t "$image" .
          docker push "$image"
          echo "image=$image" >> "$GITHUB_OUTPUT"

      - uses: aws-actions/amazon-ecs-render-task-definition@REF
        id: render
        with:
          task-definition: ecs/task-definition.json
          container-name: app
          image: ${{ steps.build.outputs.image }}

      - uses: aws-actions/amazon-ecs-deploy-task-definition@REF
        with:
          task-definition: ${{ steps.render.outputs.task-definition }}
          cluster: ${{ vars.ECS_CLUSTER }}
          service: ${{ vars.ECS_SERVICE }}
          wait-for-service-stability: true
```

## npm publish on a version tag

```yaml
name: Publish

on:
  push:
    tags: ['v*']

permissions:
  contents: read

jobs:
  publish:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm
          registry-url: https://registry.npmjs.org

      - run: npm ci

      - run: npm test

      - run: npm publish --provenance --access public
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}

  github-release:
    needs: publish
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
    steps:
      - uses: softprops/action-gh-release@REF
        with:
          generate_release_notes: true
```

## PyPI publish on a version tag

The build job has no publish rights. The publish job uses trusted publishing, so no PyPI token is stored.

```yaml
name: Publish to PyPI

on:
  push:
    tags: ['v*']

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-python@REF
        with:
          python-version-file: .python-version

      - run: pip install build

      - run: python -m build

      - uses: actions/upload-artifact@REF
        with:
          name: dist
          path: dist/
          if-no-files-found: error

  publish:
    needs: build
    runs-on: ubuntu-latest
    timeout-minutes: 15
    environment: pypi
    permissions:
      id-token: write
    steps:
      - uses: actions/download-artifact@REF
        with:
          name: dist
          path: dist/

      - uses: pypa/gh-action-pypi-publish@REF

  github-release:
    needs: publish
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
    steps:
      - uses: softprops/action-gh-release@REF
        with:
          generate_release_notes: true
```

## Dependency review and audit

A failing audit fails the run, so a scheduled failure is visible in the repository notifications.

```yaml
name: Dependency review

on:
  pull_request:
    branches: [main]
  schedule:
    - cron: '0 9 * * 1'
  workflow_dispatch:

permissions:
  contents: read

jobs:
  review:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/dependency-review-action@REF

  audit:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm

      - run: npm ci

      - run: npm audit --audit-level=high
```

## Monorepo CI with path filters

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  changes:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    permissions:
      contents: read
      pull-requests: read
    outputs:
      frontend: ${{ steps.filter.outputs.frontend }}
      backend: ${{ steps.filter.outputs.backend }}
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: dorny/paths-filter@REF
        id: filter
        with:
          filters: |
            frontend:
              - 'packages/frontend/**'
            backend:
              - 'packages/backend/**'

  frontend:
    needs: changes
    if: needs.changes.outputs.frontend == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    defaults:
      run:
        working-directory: packages/frontend
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm
          cache-dependency-path: packages/frontend/package-lock.json

      - run: npm ci

      - run: npm run lint

      - run: npm test

      - run: npm run build

  backend:
    needs: changes
    if: needs.changes.outputs.backend == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    defaults:
      run:
        working-directory: packages/backend
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm
          cache-dependency-path: packages/backend/package-lock.json

      - run: npm ci

      - run: npm test
```

## Release Please (automated versioning)

```yaml
name: Release

on:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  release:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
      pull-requests: write
    outputs:
      release_created: ${{ steps.release.outputs.release_created }}
      tag_name: ${{ steps.release.outputs.tag_name }}
    steps:
      - uses: googleapis/release-please-action@REF
        id: release
        with:
          release-type: node

  publish:
    needs: release
    if: needs.release.outputs.release_created == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm
          registry-url: https://registry.npmjs.org

      - run: npm ci

      - run: npm publish --provenance --access public
        env:
          NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

## Cloudflare Workers deploy

This template is for a project that already uses Wrangler. A pull request runs a dry run only.

```yaml
name: Deploy Worker

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm

      - run: npm ci

      - uses: cloudflare/wrangler-action@REF
        with:
          apiToken: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          command: ${{ github.ref == 'refs/heads/main' && 'deploy' || 'deploy --dry-run' }}
```

## End-to-end tests with Playwright

```yaml
name: E2E

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    - cron: '0 6 * * *'

permissions:
  contents: read

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  e2e:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: actions/setup-node@REF
        with:
          node-version-file: .nvmrc
          cache: npm

      - run: npm ci

      - run: npx playwright install --with-deps chromium

      - run: npm run build

      - run: npx playwright test
        env:
          CI: true

      - uses: actions/upload-artifact@REF
        if: failure()
        with:
          name: playwright-report
          path: playwright-report/
          retention-days: 7
```

## Security scanning (CodeQL and Trivy)

`hashFiles` is not available in a job-level `if`, so the Trivy steps carry their own condition.

```yaml
name: Security

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    - cron: '0 0 * * 1'

permissions:
  contents: read

jobs:
  codeql:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: github/codeql-action/init@REF
        with:
          languages: javascript-typescript

      - uses: github/codeql-action/analyze@REF

  trivy:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: read
      security-events: write
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: aquasecurity/trivy-action@REF
        if: hashFiles('Dockerfile') != ''
        with:
          scan-type: fs
          format: sarif
          output: trivy-results.sarif
          severity: CRITICAL,HIGH

      - uses: github/codeql-action/upload-sarif@REF
        if: hashFiles('trivy-results.sarif') != ''
        with:
          sarif_file: trivy-results.sarif
```

## Terraform plan and apply

The apply job applies the exact plan that the plan job produced. The plan file can contain secret values, so the artifact keeps a short retention.

```yaml
name: Infrastructure

on:
  push:
    branches: [main]
    paths: ['terraform/**']
  pull_request:
    branches: [main]
    paths: ['terraform/**']

permissions:
  contents: read

concurrency:
  group: terraform-${{ github.ref }}
  cancel-in-progress: false

jobs:
  plan:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
      pull-requests: write
      id-token: write
    defaults:
      run:
        working-directory: terraform
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: hashicorp/setup-terraform@REF

      - uses: aws-actions/configure-aws-credentials@REF
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}

      - run: terraform init -input=false

      - run: terraform validate

      - id: plan
        run: terraform plan -input=false -out=tfplan

      - uses: actions/upload-artifact@REF
        with:
          name: tfplan
          path: terraform/tfplan
          retention-days: 1

      - uses: actions/github-script@REF
        if: github.event_name == 'pull_request'
        env:
          PLAN: ${{ steps.plan.outputs.stdout }}
        with:
          script: |
            await github.rest.issues.createComment({
              owner: context.repo.owner,
              repo: context.repo.repo,
              issue_number: context.issue.number,
              body: '### Terraform plan\n```\n' + process.env.PLAN + '\n```'
            })

  apply:
    needs: plan
    if: github.event_name == 'push'
    runs-on: ubuntu-latest
    timeout-minutes: 30
    environment: production
    permissions:
      contents: read
      id-token: write
    defaults:
      run:
        working-directory: terraform
    steps:
      - uses: actions/checkout@REF
        with:
          persist-credentials: false

      - uses: hashicorp/setup-terraform@REF

      - uses: aws-actions/configure-aws-credentials@REF
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}

      - uses: actions/download-artifact@REF
        with:
          name: tfplan
          path: terraform

      - run: terraform init -input=false

      - run: terraform apply -input=false tfplan
```

## Dependabot for action pins

SHA pins do not update themselves. This file lets Dependabot propose a new pin and a new tag comment each week.

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```
