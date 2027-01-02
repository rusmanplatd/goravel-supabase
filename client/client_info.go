package client

import (
	"fmt"
	"regexp"
	"sort"
	"strings"
)

const (
	clientInfoHeaderName = "X-Client-Info"
	defaultClientInfo    = "goravel-supabase-go/1.0.0"
)

var clientInfoKeyRe = regexp.MustCompile(`^[A-Za-z0-9_-]+$`)

var reservedClientInfoKeys = map[string]bool{
	"sdk":       true,
	"platform":  true,
	"runtime":   true,
	"framework": true,
	"os":        true,
	"arch":      true,
	"version":   true,
	"features":  true,
}

// encodeClientInfoValue percent-encodes `;`, `%`, and every byte outside printable ASCII
// (0x20-0x7E) as uppercase UTF-8 hex bytes. Spaces (0x20) remain literal.
func encodeClientInfoValue(value string) string {
	var b strings.Builder
	b.Grow(len(value))
	for i := 0; i < len(value); i++ {
		c := value[i]
		if c < 0x20 || c > 0x7e || c == ';' || c == '%' {
			fmt.Fprintf(&b, "%%%02X", c)
		} else {
			b.WriteByte(c)
		}
	}
	return b.String()
}

func parseClientInfoKeys(header string) map[string]bool {
	keys := make(map[string]bool)
	segments := strings.Split(header, ";")
	for _, seg := range segments[1:] {
		key := strings.ToLower(strings.TrimSpace(strings.SplitN(seg, "=", 2)[0]))
		if key != "" {
			keys[key] = true
		}
	}
	return keys
}

func resolveClientInfoHeaders(callerHeaders map[string]string, defaultValue string, clientInfo map[string]string) (map[string]string, error) {
	result := make(map[string]string, len(callerHeaders)+1)
	var callerClientInfo string
	hasCallerClientInfo := false

	// Copy caller headers and locate any case-insensitive X-Client-Info.
	// Sort keys for deterministic behavior if multiple case variants exist.
	headerKeys := make([]string, 0, len(callerHeaders))
	for k := range callerHeaders {
		headerKeys = append(headerKeys, k)
	}
	sort.Strings(headerKeys)

	for _, k := range headerKeys {
		v := callerHeaders[k]
		if strings.EqualFold(k, clientInfoHeaderName) {
			callerClientInfo = v
			hasCallerClientInfo = true
			if len(clientInfo) == 0 {
				result[k] = v
			}
			continue
		}
		result[k] = v
	}

	if len(clientInfo) == 0 {
		if !hasCallerClientInfo {
			result[clientInfoHeaderName] = defaultValue
		}
		return result, nil
	}

	value := defaultValue
	if hasCallerClientInfo {
		value = callerClientInfo
	}

	seen := parseClientInfoKeys(value)
	infoKeys := make([]string, 0, len(clientInfo))
	for k := range clientInfo {
		infoKeys = append(infoKeys, k)
	}
	sort.Strings(infoKeys)

	var b strings.Builder
	b.WriteString(value)
	for _, key := range infoKeys {
		raw := clientInfo[key]
		if !clientInfoKeyRe.MatchString(key) {
			return nil, fmt.Errorf("supabase: invalid clientInfo key %q: expected only letters, numbers, underscores or hyphens", key)
		}
		lower := strings.ToLower(key)
		if reservedClientInfoKeys[lower] {
			return nil, fmt.Errorf("supabase: invalid clientInfo key %q: this parameter is reserved by the SDK", key)
		}
		if seen[lower] {
			return nil, fmt.Errorf("supabase: invalid clientInfo key %q: the X-Client-Info header already has this parameter", key)
		}
		trimmed := strings.TrimSpace(raw)
		if trimmed == "" {
			return nil, fmt.Errorf("supabase: invalid clientInfo value for %q: must be a non-empty string", key)
		}
		seen[lower] = true
		b.WriteString("; ")
		b.WriteString(key)
		b.WriteByte('=')
		b.WriteString(encodeClientInfoValue(trimmed))
	}

	result[clientInfoHeaderName] = b.String()
	return result, nil
}
