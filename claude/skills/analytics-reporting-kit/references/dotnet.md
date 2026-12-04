# .NET client library

Package: `Google.Analytics.Data.V1Beta`. The package has only prerelease versions, so `dotnet add package` without `--prerelease` fails with "There are no stable versions available". Credentials: Application Default Credentials, as the main skill file describes.

## Install

```bash
dotnet add package Google.Analytics.Data.V1Beta --prerelease
```

If `dotnet` is not available, tell the user. Do not install it.

## Example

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
