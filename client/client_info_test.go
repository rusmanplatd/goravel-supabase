package client_test

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"sync"
	"testing"

	"github.com/rusmanplatd/goravel-supabase/auth"
	"github.com/rusmanplatd/goravel-supabase/client"
	"github.com/rusmanplatd/goravel-supabase/realtime"
)

func TestWithClientInfo(t *testing.T) {
	var gotClientInfo string
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		gotClientInfo = r.Header.Get("X-Client-Info")
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`[]`))
	}))
	defer srv.Close()

	// Appends to SDK default X-Client-Info in sorted key order
	c, err := client.New(srv.URL, "anon-key", client.WithClientInfo(map[string]string{
		"via":        "my-lib/1.2.0",
		"middleware": "oauth-protected-resource",
	}))
	if err != nil {
		t.Fatalf("client.New error: %v", err)
	}
	defer c.Close()

	if _, err := c.From("items").Select("*").ExecuteRaw(context.Background()); err != nil {
		t.Fatalf("ExecuteRaw error: %v", err)
	}
	want := "goravel-supabase-go/1.0.0; middleware=oauth-protected-resource; via=my-lib/1.2.0"
	if gotClientInfo != want {
		t.Fatalf("X-Client-Info = %q, want %q", gotClientInfo, want)
	}

	// Preserves caller X-Client-Info matched case-insensitively and percent-encodes special chars
	c2, err := client.New(srv.URL, "anon-key",
		client.WithHeaders(map[string]string{"x-client-info": "custom-sdk/2.0; existing=1"}),
		client.WithClientInfo(map[string]string{
			"via": "a;b%c café",
		}),
	)
	if err != nil {
		t.Fatalf("client.New with caller header error: %v", err)
	}
	defer c2.Close()

	if _, err := c2.From("items").Select("*").ExecuteRaw(context.Background()); err != nil {
		t.Fatalf("ExecuteRaw error: %v", err)
	}
	want2 := "custom-sdk/2.0; existing=1; via=a%3Bb%25c caf%C3%A9"
	if gotClientInfo != want2 {
		t.Fatalf("X-Client-Info = %q, want %q", gotClientInfo, want2)
	}

	// Validation errors
	cases := []struct {
		name    string
		headers map[string]string
		info    map[string]string
	}{
		{name: "invalid key chars", info: map[string]string{"bad key": "1"}},
		{name: "reserved key", info: map[string]string{"SDK": "go"}},
		{name: "reserved version", info: map[string]string{"version": "1.0"}},
		{name: "duplicate existing param", headers: map[string]string{"X-Client-Info": "sdk/1; via=a"}, info: map[string]string{"VIA": "b"}},
		{name: "blank value", info: map[string]string{"via": "   "}},
	}
	for _, tc := range cases {
		var opts []client.Option
		if tc.headers != nil {
			opts = append(opts, client.WithHeaders(tc.headers))
		}
		opts = append(opts, client.WithClientInfo(tc.info))
		if _, err := client.New(srv.URL, "anon-key", opts...); err == nil {
			t.Fatalf("case %q: expected error, got nil", tc.name)
		}
	}
}

type mockRealtimeConn struct {
	mu   sync.Mutex
	sent [][]byte
	ch   chan []byte
}

func (m *mockRealtimeConn) WriteMessage(_ context.Context, _ bool, data []byte) error {
	m.mu.Lock()
	m.sent = append(m.sent, append([]byte(nil), data...))
	m.mu.Unlock()
	return nil
}

func (m *mockRealtimeConn) ReadMessage(ctx context.Context) (bool, []byte, error) {
	select {
	case msg := <-m.ch:
		return false, msg, nil
	case <-ctx.Done():
		return false, nil, ctx.Err()
	}
}

func (m *mockRealtimeConn) Close(_ int, _ string) error { return nil }

type mockRealtimeTransport struct {
	conn *mockRealtimeConn
}

func (t *mockRealtimeTransport) Dial(_ context.Context, _ string, _ http.Header) (realtime.Conn, error) {
	return t.conn, nil
}

func TestAuthToRealtimeTokenSyncAllNonSignedOutEvents(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		switch {
		case strings.Contains(r.URL.Path, "/factors/") && strings.HasSuffix(r.URL.Path, "/verify"):
			_ = json.NewEncoder(w).Encode(map[string]any{
				"access_token":  "aal2-token",
				"refresh_token": "r2",
				"token_type":    "bearer",
				"expires_in":    3600,
				"user":          map[string]any{"id": "u1"},
			})
		case strings.HasSuffix(r.URL.Path, "/verify"):
			_ = json.NewEncoder(w).Encode(map[string]any{
				"access_token":  "recovery-token",
				"refresh_token": "r3",
				"token_type":    "bearer",
				"expires_in":    3600,
				"user":          map[string]any{"id": "u1"},
			})
		default:
			_ = json.NewEncoder(w).Encode(map[string]any{
				"access_token":  "initial-token",
				"refresh_token": "r1",
				"token_type":    "bearer",
				"expires_in":    3600,
				"user":          map[string]any{"id": "u1"},
			})
		}
	}))
	defer srv.Close()

	conn := &mockRealtimeConn{ch: make(chan []byte, 8)}
	c, err := client.New(srv.URL, "anon-key",
		client.WithRealtimeTransport(&mockRealtimeTransport{conn: conn}),
		client.WithRealtimeVsn("1.0.0"),
	)
	if err != nil {
		t.Fatalf("client.New error: %v", err)
	}
	defer c.Close()

	ctx := context.Background()
	if err := c.Realtime.Connect(ctx); err != nil {
		t.Fatalf("Realtime.Connect error: %v", err)
	}
	joined := make(chan struct{}, 1)
	ch := c.Realtime.Channel("room1")
	_ = ch.Subscribe(ctx, func(status realtime.SubscribeStatus, _ error) {
		if status == realtime.SubscribeSubscribed {
			select {
			case joined <- struct{}{}:
			default:
			}
		}
	})
	// Simulate phx_reply ok so channel enters joined state and receives access_token pushes.
	conn.ch <- []byte(`{"topic":"realtime:room1","event":"phx_reply","payload":{"status":"ok","response":{}},"ref":"1"}`)
	<-joined

	// Establish initial session so MFA.Verify has an authenticated session.
	if _, err := c.Auth.SignInWithPassword(ctx, auth.SignInWithPasswordParams{Email: "a@b.com", Password: "secret"}); err != nil {
		t.Fatalf("SignInWithPassword error: %v", err)
	}

	// Trigger MFA_CHALLENGE_VERIFIED
	if _, err := c.Auth.MFA.Verify(ctx, auth.MFAVerifyParams{FactorID: "f1", ChallengeID: "c1", Code: "123456"}); err != nil {
		t.Fatalf("MFA.Verify error: %v", err)
	}
	// Trigger PASSWORD_RECOVERY
	if _, err := c.Auth.VerifyOtp(ctx, auth.VerifyOtpParams{Email: "a@b.com", Token: "123456", Type: "recovery"}); err != nil {
		t.Fatalf("VerifyOtp(recovery) error: %v", err)
	}

	conn.mu.Lock()
	var sawAAL2, sawRecovery bool
	for _, raw := range conn.sent {
		s := string(raw)
		if strings.Contains(s, `"access_token":"aal2-token"`) {
			sawAAL2 = true
		}
		if strings.Contains(s, `"access_token":"recovery-token"`) {
			sawRecovery = true
		}
	}
	conn.mu.Unlock()

	if !sawAAL2 {
		t.Fatalf("expected Realtime to receive aal2-token after MFA_CHALLENGE_VERIFIED")
	}
	if !sawRecovery {
		t.Fatalf("expected Realtime to receive recovery-token after PASSWORD_RECOVERY")
	}
}
