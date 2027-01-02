package functions_test

import (
	"context"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/rusmanplatd/goravel-supabase/functions"
)

func TestInvokeEuCentral2Region(t *testing.T) {
	var gotRegionHeader string
	var gotRegionQuery string

	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		gotRegionHeader = r.Header.Get("x-region")
		gotRegionQuery = r.URL.Query().Get("forceFunctionRegion")
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"ok":true}`))
	}))
	defer srv.Close()

	c := functions.New(srv.URL)
	if _, err := c.Invoke(context.Background(), "hello", functions.InvokeOptions{
		Region: functions.RegionEuCentral2,
	}); err != nil {
		t.Fatalf("Invoke error: %v", err)
	}
	if gotRegionHeader != "eu-central-2" {
		t.Fatalf("x-region = %q, want %q", gotRegionHeader, "eu-central-2")
	}
	if gotRegionQuery != "eu-central-2" {
		t.Fatalf("forceFunctionRegion = %q, want %q", gotRegionQuery, "eu-central-2")
	}
}
