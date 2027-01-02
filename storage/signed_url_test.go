package storage_test

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/rusmanplatd/goravel-supabase/storage"
)

func TestSignedUrlPreservesServerEscapesAndEncodesPath(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		switch r.URL.Path {
		case "/object/sign/docs/file1.txt":
			_ = json.NewEncoder(w).Encode(map[string]any{
				"signedURL": "/object/sign/docs/foo%3Fbar%20baz.txt?token=abc%2B123",
			})
		case "/object/sign/docs/file2.txt":
			_ = json.NewEncoder(w).Encode(map[string]any{
				"signedURL": "/object/sign/docs/my file.txt?token=xyz",
			})
		case "/object/sign/docs":
			_ = json.NewEncoder(w).Encode([]map[string]any{
				{"path": "foo?bar.txt", "signedURL": "/object/sign/docs/foo%3Fbar.txt?token=t1"},
				{"path": "café file.txt", "signedURL": "/object/sign/docs/café file.txt?token=t2"},
			})
		default:
			w.WriteHeader(http.StatusNotFound)
		}
	}))
	defer srv.Close()

	c := storage.New(srv.URL)

	// 1. Existing %3F and %20 escapes are preserved, server query is untouched.
	u1, err := c.From("docs").CreateSignedUrl(context.Background(), "file1.txt", 60)
	if err != nil {
		t.Fatalf("CreateSignedUrl error: %v", err)
	}
	want1 := srv.URL + "/object/sign/docs/foo%3Fbar%20baz.txt?token=abc%2B123"
	if u1 != want1 {
		t.Fatalf("signedUrl = %q, want %q", u1, want1)
	}

	// 2. Unescaped spaces in server path are encoded while preserving query and appending options.
	u2, err := c.From("docs").CreateSignedUrl(context.Background(), "file2.txt", 60, storage.SignedUrlOptions{
		Download:   "true",
		CacheNonce: "v1",
	})
	if err != nil {
		t.Fatalf("CreateSignedUrl with options error: %v", err)
	}
	want2 := srv.URL + "/object/sign/docs/my%20file.txt?token=xyz&download=&cacheNonce=v1"
	if u2 != want2 {
		t.Fatalf("signedUrl = %q, want %q", u2, want2)
	}

	// 3. Batch CreateSignedUrls handles both existing escapes and raw unicode/spaces.
	batch, err := c.From("docs").CreateSignedUrls(context.Background(), []string{"foo?bar.txt", "café file.txt"}, 60)
	if err != nil {
		t.Fatalf("CreateSignedUrls error: %v", err)
	}
	if len(batch) != 2 {
		t.Fatalf("len(batch) = %d, want 2", len(batch))
	}
	if want := srv.URL + "/object/sign/docs/foo%3Fbar.txt?token=t1"; batch[0].SignedURL != want {
		t.Fatalf("batch[0].SignedURL = %q, want %q", batch[0].SignedURL, want)
	}
	if want := srv.URL + "/object/sign/docs/caf%C3%A9%20file.txt?token=t2"; batch[1].SignedURL != want {
		t.Fatalf("batch[1].SignedURL = %q, want %q", batch[1].SignedURL, want)
	}
}
