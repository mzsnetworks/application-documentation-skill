package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"io"
	"net/http"
	"time"
)

// Reading is one sensor sample. Devices batch up to 100 per request.
type Reading struct {
	DeviceID  string    `json:"device_id"`
	Metric    string    `json:"metric"`
	Value     float64   `json:"value"`
	Timestamp time.Time `json:"ts"`
}

type ReadingHandler struct {
	Publisher  *KafkaPublisher
	SigningKey string
}

// ServeHTTP verifies the device signature, then publishes. It deliberately does not touch
// Postgres: a 202 means "accepted for processing", never "stored".
func (h *ReadingHandler) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	body, err := io.ReadAll(io.LimitReader(r.Body, 1<<20))
	if err != nil {
		http.Error(w, `{"error":"unreadable body"}`, http.StatusBadRequest)
		return
	}

	if !h.validSignature(body, r.Header.Get("X-Pulse-Signature")) {
		http.Error(w, `{"error":"bad signature"}`, http.StatusUnauthorized)
		return
	}

	var readings []Reading
	if err := json.Unmarshal(body, &readings); err != nil {
		http.Error(w, `{"error":"malformed json"}`, http.StatusBadRequest)
		return
	}
	if len(readings) > 100 {
		http.Error(w, `{"error":"batch too large"}`, http.StatusRequestEntityTooLarge)
		return
	}

	for _, reading := range readings {
		if reading.DeviceID == "" || reading.Metric == "" {
			http.Error(w, `{"error":"device_id and metric are required"}`, http.StatusBadRequest)
			return
		}
		if err := h.Publisher.Publish(r.Context(), reading); err != nil {
			http.Error(w, `{"error":"publish failed"}`, http.StatusServiceUnavailable)
			return
		}
	}

	w.WriteHeader(http.StatusAccepted)
	json.NewEncoder(w).Encode(map[string]int{"accepted": len(readings)})
}

// validSignature checks an HMAC-SHA256 of the raw body against the shared signing key. Every
// device in the fleet holds the same key, which is why rotation is a fleet-wide event.
func (h *ReadingHandler) validSignature(body []byte, presented string) bool {
	mac := hmac.New(sha256.New, []byte(h.SigningKey))
	mac.Write(body)
	expected := hex.EncodeToString(mac.Sum(nil))
	return hmac.Equal([]byte(expected), []byte(presented))
}
