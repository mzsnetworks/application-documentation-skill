package main

import (
	"log"
	"net/http"
	"os"
	"time"
)

// Config is read once at boot. Anything missing that has no default is fatal, because a
// half-configured ingest silently dropping readings is worse than a crash loop.
type Config struct {
	Addr        string
	KafkaBroker string
	Topic       string
	SigningKey  string
}

func loadConfig() Config {
	cfg := Config{
		Addr:        envOr("INGEST_ADDR", ":8081"),
		KafkaBroker: envOr("KAFKA_BROKERS", "localhost:9092"),
		Topic:       envOr("KAFKA_TOPIC_READINGS", "readings.raw"),
		SigningKey:  os.Getenv("PULSE_SIGNING_KEY"),
	}
	if cfg.SigningKey == "" {
		log.Fatal("PULSE_SIGNING_KEY is required")
	}
	return cfg
}

func envOr(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

func main() {
	cfg := loadConfig()

	publisher := NewKafkaPublisher(cfg.KafkaBroker, cfg.Topic)
	defer publisher.Close()

	mux := http.NewServeMux()
	mux.Handle("POST /v1/readings", &ReadingHandler{Publisher: publisher, SigningKey: cfg.SigningKey})
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		w.Write([]byte(`{"status":"ok"}`))
	})

	srv := &http.Server{
		Addr:         cfg.Addr,
		Handler:      mux,
		ReadTimeout:  5 * time.Second,
		WriteTimeout: 5 * time.Second,
	}

	log.Printf("ingest listening on %s, publishing to %s", cfg.Addr, cfg.Topic)
	if err := srv.ListenAndServe(); err != nil {
		log.Fatal(err)
	}
}
