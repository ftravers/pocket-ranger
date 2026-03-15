package main

import (
	"log"
	"net/http"
	"os"
	"time"

	"github.com/rs/cors"
	"github.com/trentoo/pocket-ranger-server/internal/device"
	"github.com/trentoo/pocket-ranger-server/internal/websocket"
)

func main() {
	// Get port from environment or use default
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	// Create device registry
	registry := device.NewRegistry()

	// Start cleanup routine for stale devices
	go func() {
		ticker := time.NewTicker(1 * time.Minute)
		defer ticker.Stop()
		for range ticker.C {
			registry.CleanupStale(5 * time.Minute)
		}
	}()

	// Create WebSocket handler
	wsHandler := websocket.NewHandler(registry)

	// Setup routes
	mux := http.NewServeMux()

	// WebSocket endpoint for device connections
	mux.HandleFunc("/ws", wsHandler.HandleWebSocket)

	// Health check endpoint
	mux.HandleFunc("/health", func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusOK)
		w.Write([]byte("OK"))
	})

	// Device list endpoint (for debugging)
	mux.HandleFunc("/devices", func(w http.ResponseWriter, r *http.Request) {
		devices := registry.GetAll()
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusOK)

		// Simple JSON response
		w.Write([]byte("["))
		for i, d := range devices {
			if i > 0 {
				w.Write([]byte(","))
			}
			w.Write([]byte("{"))
			w.Write([]byte("\"id\":\"" + d.ID + "\","))
			w.Write([]byte("\"type\":\"" + d.Type + "\","))
			w.Write([]byte("\"name\":\"" + d.Name + "\""))
			w.Write([]byte("}"))
		}
		w.Write([]byte("]"))
	})

	// Setup CORS
	c := cors.New(cors.Options{
		AllowedOrigins:   []string{"*"}, // TODO: Restrict in production
		AllowedMethods:   []string{"GET", "POST", "PUT", "DELETE", "OPTIONS"},
		AllowedHeaders:   []string{"*"},
		AllowCredentials: true,
	})

	handler := c.Handler(mux)

	// Start server
	log.Printf("Pocket Ranger Server starting on port %s", port)
	log.Printf("WebSocket endpoint: ws://localhost:%s/ws", port)
	log.Printf("Health check: http://localhost:%s/health", port)

	if err := http.ListenAndServe(":"+port, handler); err != nil {
		log.Fatalf("Server failed to start: %v", err)
	}
}
