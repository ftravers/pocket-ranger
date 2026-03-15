# Pocket Ranger Server

WebSocket signaling server for Pocket Ranger communication infrastructure. Enables internet-based communication between Ranger Relay (ESP32 home gateway) and Parent Mobile App.

## Architecture

### Communication Flow
```
Pocket Ranger (Child)
    ↕ LoRa (2.4GHz, 250bps-5.5kbps)
Ranger Relay (Home Gateway)
    ↕ WebSocket over Internet
Pocket Ranger Server (VPS)
    ↕ WebSocket over Internet
Parent Mobile App
```

### Adaptive Communication Modes

Based on LoRa signal strength and bandwidth:

- **Voice Mode** (<4 km): CODEC2 voice at 2.4 kbps
- **Text Mode** (4-11 km): Predefined text messages at 40 bps
- **Emergency Mode** (11-15 km): Emergency beacon only at 10 bps
- **Offline**: No signal

## Features

- WebSocket-based device registration and discovery
- Message routing between paired devices
- WebRTC signaling for voice calls
- Status updates with bandwidth/mode information
- Minimal RAM footprint (10-20 MB)
- Health check endpoint
- Auto-cleanup of stale connections

## Memory Usage

Optimized for minimal VPS resource usage:

- **RAM**: 10-20 MB (vs 100+ MB for Node.js/Python)
- **Binary Size**: 5-15 MB (single static binary)
- **Docker Image**: <20 MB (using scratch base)

## Protocol

### WebSocket Endpoint

```
ws://your-vps-ip:8080/ws
```

### Message Types

**Registration:**
```json
{
  "type": "register",
  "from": "device-id",
  "timestamp": "2026-03-11T12:00:00Z",
  "payload": {
    "device_id": "ranger-relay-001",
    "device_type": "ranger_relay",
    "name": "Home Relay"
  }
}
```

**Status Update:**
```json
{
  "type": "status",
  "from": "ranger-relay-001",
  "timestamp": "2026-03-11T12:00:00Z",
  "payload": {
    "device_id": "pocket-ranger-001",
    "battery_level": 85,
    "signal_rssi": -95,
    "signal_snr": 8.5,
    "comm_mode": "text",
    "estimated_range_meters": 8000,
    "latitude": 37.7749,
    "longitude": -122.4194
  }
}
```

**Text Message:**
```json
{
  "type": "text",
  "from": "mobile-app-001",
  "to": "ranger-relay-001",
  "timestamp": "2026-03-11T12:00:00Z",
  "payload": {
    "message": "Are you OK?",
    "message_id": 1
  }
}
```

**Emergency Alert:**
```json
{
  "type": "emergency",
  "from": "ranger-relay-001",
  "timestamp": "2026-03-11T12:00:00Z",
  "payload": {
    "latitude": 37.7749,
    "longitude": -122.4194,
    "message": "Child pressed emergency button"
  }
}
```

**WebRTC Signaling:**
```json
{
  "type": "signal",
  "from": "mobile-app-001",
  "to": "ranger-relay-001",
  "timestamp": "2026-03-11T12:00:00Z",
  "payload": {
    "type": "offer",
    "sdp": "v=0\r\no=- ..."
  }
}
```

## Development

### Prerequisites

- Go 1.21 or higher

### Build

```bash
cd server
go mod download
go build -o pocket-ranger-server ./cmd/server
```

### Run Locally

```bash
./pocket-ranger-server
```

Server will start on port 8080 (configurable via `PORT` environment variable).

### Endpoints

- `ws://localhost:8080/ws` - WebSocket endpoint
- `http://localhost:8080/health` - Health check
- `http://localhost:8080/devices` - List connected devices (debug)

## Deployment

### Docker Deployment

1. **Build Docker image:**
```bash
cd server/deployments/docker
docker-compose build
```

2. **Run with Docker Compose:**
```bash
docker-compose up -d
```

3. **Check logs:**
```bash
docker-compose logs -f
```

4. **Stop server:**
```bash
docker-compose down
```

### VPS Deployment

1. **Copy files to VPS:**
```bash
scp -r server user@your-vps-ip:~/pocket-ranger-server
```

2. **SSH into VPS:**
```bash
ssh user@your-vps-ip
```

3. **Install Docker (if not installed):**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

4. **Deploy:**
```bash
cd ~/pocket-ranger-server/deployments/docker
docker-compose up -d
```

5. **Configure firewall:**
```bash
sudo ufw allow 8080/tcp
```

6. **Setup systemd service (optional):**
Create `/etc/systemd/system/pocket-ranger.service`:
```ini
[Unit]
Description=Pocket Ranger Server
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/user/pocket-ranger-server/deployments/docker
ExecStart=/usr/bin/docker-compose up -d
ExecStop=/usr/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable pocket-ranger
sudo systemctl start pocket-ranger
```

### Production Considerations

1. **HTTPS/WSS**: Use nginx or Caddy as reverse proxy for TLS:
```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location /ws {
        proxy_pass http://localhost:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

2. **Authentication**: Implement device authentication tokens

3. **Rate Limiting**: Add rate limiting to prevent abuse

4. **Monitoring**: Use Prometheus + Grafana for monitoring

## Testing

### Test WebSocket Connection

Using `websocat` tool:

```bash
# Install websocat
cargo install websocat

# Connect and register
websocat ws://localhost:8080/ws

# Send registration (paste this JSON):
{"type":"register","from":"test-device","timestamp":"2026-03-11T12:00:00Z","payload":{"device_id":"test-device","device_type":"mobile_app","name":"Test Device"}}
```

### Health Check

```bash
curl http://localhost:8080/health
```

## Directory Structure

```
server/
├── cmd/
│   └── server/          # Main application entry point
│       └── main.go
├── internal/            # Private application code
│   ├── device/          # Device registry
│   │   └── registry.go
│   └── websocket/       # WebSocket handlers
│       └── handler.go
├── pkg/                 # Public libraries
│   └── protocol/        # Message protocol definitions
│       └── messages.go
├── deployments/
│   └── docker/          # Docker configuration
│       ├── Dockerfile
│       └── docker-compose.yml
├── go.mod
├── go.sum
└── README.md
```

## Next Steps

- [ ] Implement device pairing/authentication
- [ ] Add FCM push notification support
- [ ] Implement STUN/TURN server for WebRTC NAT traversal
- [ ] Add database for persistent device registry
- [ ] Implement message history and offline message queue
- [ ] Add metrics and logging
- [ ] Setup CI/CD pipeline
