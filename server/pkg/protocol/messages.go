package protocol

import "time"

// Message types
const (
	MsgTypeRegister      = "register"
	MsgTypeUnregister    = "unregister"
	MsgTypeCall          = "call"
	MsgTypeCallResponse  = "call_response"
	MsgTypeText          = "text"
	MsgTypeEmergency     = "emergency"
	MsgTypeStatus        = "status"
	MsgTypeSignal        = "signal" // WebRTC signaling
)

// Device types
const (
	DeviceTypeRangerRelay = "ranger_relay"
	DeviceTypeMobileApp   = "mobile_app"
	DeviceTypePocketRanger = "pocket_ranger"
)

// Communication modes based on LoRa bandwidth
const (
	ModeVoice     = "voice"      // CODEC2 at close range (<4km)
	ModeText      = "text"       // Predefined messages (4-11km)
	ModeEmergency = "emergency"  // Beacon only (11-15km)
	ModeOffline   = "offline"    // No signal
)

// Base message structure
type Message struct {
	Type      string    `json:"type"`
	From      string    `json:"from"`
	To        string    `json:"to,omitempty"`
	Timestamp time.Time `json:"timestamp"`
	Payload   any       `json:"payload,omitempty"`
}

// Device registration
type RegisterPayload struct {
	DeviceID   string `json:"device_id"`
	DeviceType string `json:"device_type"`
	Name       string `json:"name,omitempty"`
}

// Status update from Ranger Relay about Pocket Ranger connection
type StatusPayload struct {
	DeviceID      string  `json:"device_id"`
	BatteryLevel  int     `json:"battery_level"`
	SignalRSSI    int     `json:"signal_rssi"`
	SignalSNR     float64 `json:"signal_snr"`
	CommMode      string  `json:"comm_mode"` // voice/text/emergency/offline
	EstimatedRange int    `json:"estimated_range_meters"`
	Latitude      float64 `json:"latitude,omitempty"`
	Longitude     float64 `json:"longitude,omitempty"`
}

// Text message
type TextPayload struct {
	Message string `json:"message"`
	MessageID int  `json:"message_id,omitempty"` // For predefined messages
}

// Emergency alert
type EmergencyPayload struct {
	Latitude  float64 `json:"latitude"`
	Longitude float64 `json:"longitude"`
	Message   string  `json:"message,omitempty"`
}

// WebRTC signaling
type SignalPayload struct {
	Type        string `json:"type"` // offer/answer/ice
	SDP         string `json:"sdp,omitempty"`
	Candidate   string `json:"candidate,omitempty"`
	SDPMLineIndex int  `json:"sdpMLineIndex,omitempty"`
}

// Call initiation
type CallPayload struct {
	CallID string `json:"call_id"`
	Mode   string `json:"mode"` // voice/text
}

// Call response
type CallResponsePayload struct {
	CallID   string `json:"call_id"`
	Accepted bool   `json:"accepted"`
}
