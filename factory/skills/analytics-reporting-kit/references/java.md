# Java client library

Artifact: `com.google.analytics:google-analytics-data`. The artifact `com.google.cloud:google-cloud-analytics-data` does not exist on Maven Central. Credentials: Application Default Credentials, as the main skill file describes.

## Find the current version

```bash
curl -s https://repo1.maven.org/maven2/com/google/analytics/google-analytics-data/maven-metadata.xml | rg -o '<release>[^<]+'
```

Use the number that the command prints in place of `RELEASE_VERSION` below. Check the minimum Java version of the project against the Java level of the artifact before you add it.

## Install

Maven, inside `<dependencies>`:

```xml
<dependency>
  <groupId>com.google.analytics</groupId>
  <artifactId>google-analytics-data</artifactId>
  <version>RELEASE_VERSION</version>
</dependency>
```

Gradle:

```groovy
implementation 'com.google.analytics:google-analytics-data:RELEASE_VERSION'
```

## Example

```java
import com.google.analytics.data.v1beta.BetaAnalyticsDataClient;
import com.google.analytics.data.v1beta.DateRange;
import com.google.analytics.data.v1beta.Dimension;
import com.google.analytics.data.v1beta.Metric;
import com.google.analytics.data.v1beta.RunReportRequest;
import com.google.analytics.data.v1beta.RunReportResponse;

public class DataApiDemo {
  public static void main(String[] args) throws Exception {
    try (BetaAnalyticsDataClient client = BetaAnalyticsDataClient.create()) {
      RunReportRequest request =
          RunReportRequest.newBuilder()
              .setProperty("properties/PROPERTY_ID")
              .addDimensions(Dimension.newBuilder().setName("city"))
              .addMetrics(Metric.newBuilder().setName("activeUsers"))
              .addDateRanges(DateRange.newBuilder().setStartDate("28daysAgo").setEndDate("today"))
              .build();

      RunReportResponse response = client.runReport(request);
      response
          .getRowsList()
          .forEach(
              row ->
                  System.out.printf(
                      "%s, %s%n",
                      row.getDimensionValues(0).getValue(), row.getMetricValues(0).getValue()));
    }
  }
}
```
