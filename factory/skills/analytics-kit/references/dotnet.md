# .NET client libraries

The Admin API and the Data API use two packages. Read only the section of the mode that you run.

## Admin API

Package: `Google.Analytics.Admin.V1Beta`. Credentials: Application Default Credentials, as the main skill file describes. The `v1alpha` package is `Google.Analytics.Admin.V1Alpha`.

The package has only prerelease versions. Add it with `--prerelease`, or `dotnet add package` finds no version.

### Check the package versions

List the versions and compare the target framework with `dotnet --version`:

```bash
curl -s https://api.nuget.org/v3-flatcontainer/google.analytics.admin.v1beta/index.json
```

### Install

```bash
dotnet add package Google.Analytics.Admin.V1Beta --prerelease
```

If `dotnet` is not available, tell the user. Do not install it.

### Example

Lists every account that the signed-in user can see, with its properties. The `await foreach` loop follows the page tokens.

```csharp
using System;
using System.Threading.Tasks;
using Google.Analytics.Admin.V1Beta;

internal static class Program
{
    private static async Task Main()
    {
        AnalyticsAdminServiceClient client = await AnalyticsAdminServiceClient.CreateAsync();

        await foreach (AccountSummary summary in client.ListAccountSummariesAsync(new ListAccountSummariesRequest()))
        {
            Console.WriteLine($"{summary.DisplayName} {summary.Account}");
            foreach (PropertySummary property in summary.PropertySummaries)
            {
                Console.WriteLine($"  {property.DisplayName} {property.Property}");
            }
        }
    }
}
```

## Data API

Package: `Google.Analytics.Data.V1Beta`. The package has only prerelease versions, so `dotnet add package` without `--prerelease` fails with "There are no stable versions available". Credentials: Application Default Credentials, as the main skill file describes.

### Install

```bash
dotnet add package Google.Analytics.Data.V1Beta --prerelease
```

If `dotnet` is not available, tell the user. Do not install it.

### Example

```csharp
using System;
using System.Threading.Tasks;
using Google.Analytics.Data.V1Beta;

class Program
{
    static async Task Main()
    {
        BetaAnalyticsDataClient client = await BetaAnalyticsDataClient.CreateAsync();

        RunReportRequest request = new RunReportRequest
        {
            Property = "properties/PROPERTY_ID",
            Dimensions = { new Dimension { Name = "city" } },
            Metrics = { new Metric { Name = "activeUsers" } },
            DateRanges = { new DateRange { StartDate = "28daysAgo", EndDate = "today" } }
        };

        RunReportResponse response = await client.RunReportAsync(request);
        foreach (Row row in response.Rows)
        {
            Console.WriteLine($"{row.DimensionValues[0].Value}, {row.MetricValues[0].Value}");
        }
    }
}
```
