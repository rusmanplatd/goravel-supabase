package postgrest_test

import (
	"context"
	"net/http"
	"net/http/httptest"
	"net/url"
	"testing"

	"github.com/rusmanplatd/goravel-supabase/postgrest"
)

func TestReservedFilterColumnQuoting(t *testing.T) {
	c := postgrest.New("https://example.supabase.co/rest/v1")

	rawURL := c.From("items").
		Select("*").
		Eq("limit", 10).
		Gt("order", 2).
		Eq("select", "a").
		Eq("columns", "b").
		Eq("on_conflict", "c").
		Eq("offset", 3).
		Eq("and", "d").
		Eq("or", "e").
		Eq("plans.order", 1).
		Lt("plans.limit", 5).
		Eq("plans.select", "x").
		Gt(`"order"`, 9).
		Match(map[string]any{"offset": 7}).
		URL()

	u, err := url.Parse(rawURL)
	if err != nil {
		t.Fatalf("url.Parse error: %v", err)
	}
	q := u.Query()

	checks := map[string]string{
		`"limit"`:       "eq.10",
		`"select"`:      "eq.a",
		`"columns"`:     "eq.b",
		`"on_conflict"`: "eq.c",
		`"and"`:         "eq.d",
		`"or"`:          "eq.e",
		`plans."order"`: "eq.1",
		`plans."limit"`: "lt.5",
		`plans.select`:  "eq.x",
	}
	for k, want := range checks {
		if got := q.Get(k); got != want {
			t.Fatalf("query[%s] = %q, want %q (all: %v)", k, got, want, q)
		}
	}

	// Both Gt("order", 2) and Gt(`"order"`, 9) target `"order"` without double-quoting again.
	orders := q[`"order"`]
	if len(orders) != 2 || orders[0] != "gt.2" || orders[1] != "gt.9" {
		t.Fatalf(`query["order"] = %v, want [gt.2 gt.9]`, orders)
	}
	// Match({"offset": 7}) also quotes `"offset"`.
	offsets := q[`"offset"`]
	if len(offsets) != 2 {
		t.Fatalf(`query["offset"] = %v, want 2 entries`, offsets)
	}
	// Top-level select=* request option remains unquoted.
	if got := q.Get("select"); got != "*" {
		t.Fatalf("select = %q, want *", got)
	}
}

func TestPreferHeaderReplacement(t *testing.T) {
	var gotPrefer string
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		gotPrefer = r.Header.Get("Prefer")
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`[]`))
	}))
	defer srv.Close()

	c := postgrest.New(srv.URL, postgrest.WithHeaders(map[string]string{
		"Prefer": "timezone=UTC, count=planned, tx=commit, handling=lenient, max-affected=10",
	}))

	// 1. RPC preserves timezone/tx/handling while replacing count and adding return=minimal
	if _, err := c.RPC("fn", map[string]any{"filter": map[string]any{"a": 1}}, postgrest.RPCOptions{
		Head:  true,
		Count: postgrest.CountExact,
	}).ExecuteRaw(context.Background()); err != nil {
		t.Fatalf("RPC error: %v", err)
	}
	wantRPC := "timezone=UTC, tx=commit, handling=lenient, max-affected=10, count=exact, return=minimal"
	if gotPrefer != wantRPC {
		t.Fatalf("RPC Prefer = %q, want %q", gotPrefer, wantRPC)
	}

	// 2. Rollback replaces tx=commit without dropping timezone=UTC
	if _, err := c.From("items").Select("*").Rollback().ExecuteRaw(context.Background()); err != nil {
		t.Fatalf("Rollback error: %v", err)
	}
	wantRollback := "timezone=UTC, count=planned, handling=lenient, max-affected=10, tx=rollback"
	if gotPrefer != wantRollback {
		t.Fatalf("Rollback Prefer = %q, want %q", gotPrefer, wantRollback)
	}

	// 3. MaxAffected replaces handling=lenient and max-affected=10
	if _, err := c.From("items").Update(map[string]any{"a": 1}).MaxAffected(3).ExecuteRaw(context.Background()); err != nil {
		t.Fatalf("MaxAffected error: %v", err)
	}
	wantMax := "timezone=UTC, count=planned, tx=commit, handling=strict, max-affected=3"
	if gotPrefer != wantMax {
		t.Fatalf("MaxAffected Prefer = %q, want %q", gotPrefer, wantMax)
	}
}
