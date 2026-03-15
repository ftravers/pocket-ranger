package device

import (
	"sync"
	"time"

	"github.com/gorilla/websocket"
)

// Device represents a connected device
type Device struct {
	ID          string
	Type        string
	Name        string
	Conn        *websocket.Conn
	LastSeen    time.Time
	Status      interface{} // Latest status payload
}

// Registry manages connected devices
type Registry struct {
	mu      sync.RWMutex
	devices map[string]*Device
}

// NewRegistry creates a new device registry
func NewRegistry() *Registry {
	return &Registry{
		devices: make(map[string]*Device),
	}
}

// Register adds a device to the registry
func (r *Registry) Register(id, deviceType, name string, conn *websocket.Conn) {
	r.mu.Lock()
	defer r.mu.Unlock()

	r.devices[id] = &Device{
		ID:       id,
		Type:     deviceType,
		Name:     name,
		Conn:     conn,
		LastSeen: time.Now(),
	}
}

// Unregister removes a device from the registry
func (r *Registry) Unregister(id string) {
	r.mu.Lock()
	defer r.mu.Unlock()

	if device, exists := r.devices[id]; exists {
		device.Conn.Close()
		delete(r.devices, id)
	}
}

// Get retrieves a device by ID
func (r *Registry) Get(id string) (*Device, bool) {
	r.mu.RLock()
	defer r.mu.RUnlock()

	device, exists := r.devices[id]
	return device, exists
}

// UpdateLastSeen updates the last seen timestamp
func (r *Registry) UpdateLastSeen(id string) {
	r.mu.Lock()
	defer r.mu.Unlock()

	if device, exists := r.devices[id]; exists {
		device.LastSeen = time.Now()
	}
}

// UpdateStatus updates device status
func (r *Registry) UpdateStatus(id string, status interface{}) {
	r.mu.Lock()
	defer r.mu.Unlock()

	if device, exists := r.devices[id]; exists {
		device.Status = status
		device.LastSeen = time.Now()
	}
}

// GetAll returns all devices
func (r *Registry) GetAll() []*Device {
	r.mu.RLock()
	defer r.mu.RUnlock()

	devices := make([]*Device, 0, len(r.devices))
	for _, device := range r.devices {
		devices = append(devices, device)
	}
	return devices
}

// FindPairedDevices finds devices that should be paired
// For example, a mobile app and its corresponding ranger relay
func (r *Registry) FindPairedDevices(deviceID string) []*Device {
	r.mu.RLock()
	defer r.mu.RUnlock()

	// TODO: Implement pairing logic based on user accounts
	// For now, just return all other devices
	devices := make([]*Device, 0)
	for id, device := range r.devices {
		if id != deviceID {
			devices = append(devices, device)
		}
	}
	return devices
}

// CleanupStale removes devices that haven't been seen in a while
func (r *Registry) CleanupStale(timeout time.Duration) {
	r.mu.Lock()
	defer r.mu.Unlock()

	now := time.Now()
	for id, device := range r.devices {
		if now.Sub(device.LastSeen) > timeout {
			device.Conn.Close()
			delete(r.devices, id)
		}
	}
}
