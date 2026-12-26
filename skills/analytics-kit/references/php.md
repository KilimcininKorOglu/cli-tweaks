# PHP client libraries

The Admin API and the Data API use two packages. Read only the section of the mode that you run.

## Admin API

Package: `google/analytics-admin`. Credentials: Application Default Credentials, as the main skill file describes. The package holds the `v1beta` and the `v1alpha` clients in the namespaces `Google\Analytics\Admin\V1beta` and `Google\Analytics\Admin\V1alpha`.

### Check the PHP requirement

Read the minimum PHP version of the package and compare it with `php --version`:

```bash
curl -s https://repo.packagist.org/p2/google/analytics-admin.json | python3 -I -c 'import sys, json; print(json.load(sys.stdin)["packages"]["google/analytics-admin"][0]["require"])'
```

### Install

```bash
composer require google/analytics-admin
```

If `composer` is not available, tell the user. Do not install it.

### Example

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

## Data API

Package: `google/analytics-data`. Credentials: Application Default Credentials, as the main skill file describes.

### Check the PHP requirement

Read the minimum PHP version of the package and compare it with `php --version`:

```bash
curl -s https://repo.packagist.org/p2/google/analytics-data.json | python3 -I -c 'import sys, json; print(json.load(sys.stdin)["packages"]["google/analytics-data"][0]["require"]["php"])'
```

### Install

```bash
composer require google/analytics-data
```

If `composer` is not available, tell the user. Do not install it.

### Example

```php
<?php

require_once __DIR__ . '/vendor/autoload.php';

use Google\Analytics\Data\V1beta\Client\BetaAnalyticsDataClient;
use Google\Analytics\Data\V1beta\DateRange;
use Google\Analytics\Data\V1beta\Dimension;
use Google\Analytics\Data\V1beta\Metric;
use Google\Analytics\Data\V1beta\RunReportRequest;

$client = new BetaAnalyticsDataClient();

$request = (new RunReportRequest())
    ->setProperty('properties/PROPERTY_ID')
    ->setDimensions([new Dimension(['name' => 'city'])])
    ->setMetrics([new Metric(['name' => 'activeUsers'])])
    ->setDateRanges([new DateRange(['start_date' => '28daysAgo', 'end_date' => 'today'])]);

$response = $client->runReport($request);

foreach ($response->getRows() as $row) {
    printf("%s, %s\n", $row->getDimensionValues()[0]->getValue(), $row->getMetricValues()[0]->getValue());
}
```
