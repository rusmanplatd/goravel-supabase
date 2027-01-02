package postgrest

import (
	"net/http"
	"strings"
)

// preferenceKey returns the case-sensitive key of a Prefer token (the substring before `=`),
// or "" when the token has no `=`. PostgREST matches preference keys case-sensitively and uses
// the first occurrence of a repeated preference.
func preferenceKey(pref string) (key string, hasValue bool) {
	if idx := strings.IndexByte(pref, '='); idx != -1 {
		return pref[:idx], true
	}
	return "", false
}

// applyPreferences sets preferences on headers, removing any earlier preference in the Prefer
// header whose key conflicts with one of the incoming preferences while preserving unrelated
// preferences (such as timezone=).
func applyPreferences(headers http.Header, preferences ...string) {
	if len(preferences) == 0 {
		return
	}

	replaceKeys := make(map[string]bool, len(preferences))
	replaceValueless := false
	for _, p := range preferences {
		if k, ok := preferenceKey(p); ok {
			replaceKeys[k] = true
		} else {
			replaceValueless = true
		}
	}

	var kept []string
	for _, raw := range headers.Values("Prefer") {
		for _, part := range strings.Split(raw, ",") {
			p := strings.TrimSpace(part)
			if p == "" {
				continue
			}
			k, ok := preferenceKey(p)
			if ok && replaceKeys[k] {
				continue
			}
			if !ok && replaceValueless {
				continue
			}
			kept = append(kept, p)
		}
	}

	kept = append(kept, preferences...)
	headers.Set("Prefer", strings.Join(kept, ", "))
}
