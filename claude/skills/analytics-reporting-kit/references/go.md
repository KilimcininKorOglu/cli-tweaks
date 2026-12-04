# Go client library

The Data API client for Go is the generated REST client in `google.golang.org/api`, package `analyticsdata/v1beta`. The path `cloud.google.com/go/analytics/data/apiv1beta` does not exist: the module `cloud.google.com/go/analytics` holds the Admin API only, and `go get` on the old data path fails.

Credentials: Application Default Credentials, as the main skill file describes. The service reads them when it is created.

## Install

Run this in the module directory:

```bash
go get google.golang.org/api/analyticsdata/v1beta
```

If `go` is not available, tell the user. Do not install Go.

## Example

```go
package main

import (
	"context"
	"fmt"
	"log"

	analyticsdata "google.golang.org/api/analyticsdata/v1beta"
)

func main() {
	ctx := context.Background()

	service, err := analyticsdata.NewService(ctx)
	if err != nil {
		log.Fatalf("create the service: %v", err)
	}

	request := &analyticsdata.RunReportRequest{
		Dimensions: []*analyticsdata.Dimension{{Name: "city"}},
		Metrics:    []*analyticsdata.Metric{{Name: "activeUsers"}},
		DateRanges: []*analyticsdata.DateRange{{StartDate: "28daysAgo", EndDate: "today"}},
	}

	response, err := service.Properties.RunReport("properties/PROPERTY_ID", request).Context(ctx).Do()
	if err != nil {
		log.Fatalf("run the report: %v", err)
	}

	for _, row := range response.Rows {
		fmt.Printf("%s, %s\n", row.DimensionValues[0].Value, row.MetricValues[0].Value)
	}
}
```
