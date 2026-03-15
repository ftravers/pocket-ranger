package websocket

import (
	"encoding/json"
	"log"
	"net/http"
	"time"

	"github.com/gorilla/websocket"
	"github.com/trentoo/pocket-ranger-server/internal/device"
	"github.com/trentoo/pocket-ranger-server/pkg/protocol"
)

var upgrader = websocket.Upgrader{
	CheckOrigin: func(r *http.Request) bool {
		return true // TODO: Implement proper origin checking
	},
	ReadBufferSize:  1024,
	WriteBufferSize: 1024,
}

// Handler manages WebSocket connections
type Handler struct {
	registry *device.Registry
}

// NewHandler creates a new WebSocket handler
func NewHandler(registry *device.Registry) *Handler {
	return &Handler{
		registry: registry,
	}
}

// HandleWebSocket handles WebSocket upgrade and connection
func (h *Handler) HandleWebSocket(w http.ResponseWriter, r *http.Request) {
	conn, err := upgrader.Upgrade(w, r, nil)
	if err != nil {
		log.Printf("Failed to upgrade connection: %v", err)
		return
	}

	// Read initial registration message
	var regMsg protocol.Message
	if err := conn.ReadJSON(&regMsg); err != nil {
		log.Printf("Failed to read registration: %v", err)
		conn.Close()
		return
	}

	if regMsg.Type != protocol.MsgTypeRegister {
		log.Printf("First message must be register, got: %s", regMsg.Type)
		conn.Close()
		return
	}

	// Parse registration payload
	payloadBytes, _ := json.Marshal(regMsg.Payload)
	var regPayload protocol.RegisterPayload
	if err := json.Unmarshal(payloadBytes, &regPayload); err != nil {
		log.Printf("Failed to parse registration payload: %v", err)
		conn.Close()
		return
	}

	// Register device
	deviceID := regPayload.DeviceID
	h.registry.Register(deviceID, regPayload.DeviceType, regPayload.Name, conn)
	log.Printf("Device registered: %s (%s)", deviceID, regPayload.DeviceType)

	// Start handling messages
	go h.handleMessages(deviceID, conn)

	// Send registration confirmation
	response := protocol.Message{
		Type:      "registered",
		From:      "server",
		To:        deviceID,
		Timestamp: time.Now(),
		Payload: map[string]string{
			"status": "connected",
		},
	}
	conn.WriteJSON(response)
}

// handleMessages processes incoming messages from a device
func (h *Handler) handleMessages(deviceID string, conn *websocket.Conn) {
	defer func() {
		h.registry.Unregister(deviceID)
		log.Printf("Device disconnected: %s", deviceID)
	}()

	// Set read deadline
	conn.SetReadDeadline(time.Now().Add(60 * time.Second))
	conn.SetPongHandler(func(string) error {
		conn.SetReadDeadline(time.Now().Add(60 * time.Second))
		return nil
	})

	// Start ping ticker
	ticker := time.NewTicker(30 * time.Second)
	defer ticker.Stop()

	go func() {
		for range ticker.C {
			if err := conn.WriteMessage(websocket.PingMessage, nil); err != nil {
				return
			}
		}
	}()

	for {
		var msg protocol.Message
		if err := conn.ReadJSON(&msg); err != nil {
			if websocket.IsUnexpectedCloseError(err, websocket.CloseGoingAway, websocket.CloseAbnormalClosure) {
				log.Printf("Error reading message from %s: %v", deviceID, err)
			}
			break
		}

		// Update last seen
		h.registry.UpdateLastSeen(deviceID)

		// Set message sender
		msg.From = deviceID
		msg.Timestamp = time.Now()

		// Route message based on type
		h.routeMessage(&msg)
	}
}

// routeMessage routes a message to the appropriate destination
func (h *Handler) routeMessage(msg *protocol.Message) {
	log.Printf("Routing message: type=%s from=%s to=%s", msg.Type, msg.From, msg.To)

	switch msg.Type {
	case protocol.MsgTypeStatus:
		// Update device status in registry
		h.registry.UpdateStatus(msg.From, msg.Payload)
		// Forward to paired devices (e.g., mobile app)
		h.forwardToPairedDevices(msg)

	case protocol.MsgTypeCall, protocol.MsgTypeCallResponse, protocol.MsgTypeSignal:
		// WebRTC signaling - forward to specific device
		if msg.To != "" {
			h.forwardToDevice(msg, msg.To)
		}

	case protocol.MsgTypeText:
		// Forward text message to destination
		if msg.To != "" {
			h.forwardToDevice(msg, msg.To)
		} else {
			h.forwardToPairedDevices(msg)
		}

	case protocol.MsgTypeEmergency:
		// Emergency - forward to all paired devices
		h.forwardToPairedDevices(msg)
		// TODO: Could also trigger push notifications here

	default:
		log.Printf("Unknown message type: %s", msg.Type)
	}
}

// forwardToDevice forwards a message to a specific device
func (h *Handler) forwardToDevice(msg *protocol.Message, deviceID string) {
	device, exists := h.registry.Get(deviceID)
	if !exists {
		log.Printf("Device not found: %s", deviceID)
		return
	}

	if err := device.Conn.WriteJSON(msg); err != nil {
		log.Printf("Failed to send message to %s: %v", deviceID, err)
	}
}

// forwardToPairedDevices forwards a message to all paired devices
func (h *Handler) forwardToPairedDevices(msg *protocol.Message) {
	devices := h.registry.FindPairedDevices(msg.From)
	for _, device := range devices {
		if err := device.Conn.WriteJSON(msg); err != nil {
			log.Printf("Failed to send message to %s: %v", device.ID, err)
		}
	}
}
