# PHP client library

Package: `google/analytics-admin`. Credentials: Application Default Credentials, as the main skill file describes. The package holds the `v1beta` and the `v1alpha` clients in the namespaces `Google\Analytics\Admin\V1beta` and `Google\Analytics\Admin\V1alpha`.

## Check the PHP requirement

Read the minimum PHP version of the package and compare it with `php --version`:

```bash
curl -s https://repo.packagist.org/p2/google/analytics-admin.json | python3 -I -c 'import sys, json; print(json.load(sys.stdin)["packages"]["google/analytics-admin"][0]["require"])'
```

## Install

```bash
composer require google/analytics-admin
```

If `composer` is not available, tell the user. Do not install it.

## Example

Lists every account that the signed-in user can see, with its properties. The paged response follows the page tokens while the loop runs.

```php
<?php

require_once __DIR__ . '/vendor/autoload.php';

use Google\Analytics\Admin\V1beta\Client\AnalyticsAdminServiceClient;
use Google\Analytics\Admin\V1beta\ListAccountSummariesRequest;

$client = new AnalyticsAdminServiceClient();

try {
    $summaries = $client->listAccountSummaries(new ListAccountSummariesRequest());

    foreach ($summaries as $summary) {
        printf("%s %s\n", $summary->getDisplayName(), $summary->getAccount());
        foreach ($summary->getPropertySummaries() as $property) {
            printf("  %s %s\n", $property->getDisplayName(), $property->getProperty());
        }
    }
} finally {
    $client->close();
}
```
