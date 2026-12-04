# Go client library

Go has two libraries for the Admin API. Credentials for both: Application Default Credentials, as the main skill file describes.

| Library | Version | Transport |
|---------|---------|-----------|
| `google.golang.org/api/analyticsadmin/v1beta` | `v1beta` | REST |
| `cloud.google.com/go/analytics/admin/apiv1alpha` | `v1alpha` | gRPC |

There is no `apiv1beta` package in `cloud.google.com/go/analytics`. Use the REST library for `v1beta`. Use the gRPC library only for a feature that `v1alpha` alone has.

## Check the Go requirement

Read the `go` directive of the module after you add it, and compare it with `go version`:

```bash
go list -m -f '{{.GoVersion}}' google.golang.org/api
```

## Install

Run this in the module directory:

```bash
go get google.golang.org/api/analyticsadmin/v1beta
```

If `go` is not available, tell the user. Do not install Go.

## Example

Lists every account that the signed-in user can see, with its properties. `Pages` follows the page tokens.

```go
package main

import (
	"context"
	"fmt"
	"log"

	analyticsadmin "google.golang.org/api/analyticsadmin/v1beta"
)

func main() {
	ctx := context.Background()

	service, err := analyticsadmin.NewService(ctx)
	if err != nil {
		log.Fatalf("create service: %v", err)
	}

	err = service.AccountSummaries.List().Pages(ctx,
		func(page *analyticsadmin.GoogleAnalyticsAdminV1betaListAccountSummariesResponse) error {
			for _, summary := range page.AccountSummaries {
				fmt.Printf("%s %s\n", summary.DisplayName, summary.Account)
				for _, property := range summary.PropertySummaries {
					fmt.Printf("  %s %s\n", property.DisplayName, property.Property)
				}
			}
			return nil
		})
	if err != nil {
		log.Fatalf("list account summaries: %v", err)
	}
}
```

## The v1alpha gRPC client

```bash
go get cloud.google.com/go/analytics/admin/apiv1alpha
```

The package name is `admin`, the constructor is `admin.NewAnalyticsAdminClient(ctx)` and the request type is `adminpb.ListAccountSummariesRequest` from `cloud.google.com/go/analytics/admin/apiv1alpha/adminpb`.
