import 'incoming_call.dart';

/// Device state model representing the Pocket Ranger device status
class DeviceState {
  final String childName;
  final LocationData location;
  final int batteryLevel;
  final DateTime lastUpdate;
  final List<Alert> alerts;
  final bool geofenceActive;
  final ConnectionStatus connectionStatus;
  final IncomingCall? incomingCall;

  DeviceState({
    required this.childName,
    required this.location,
    required this.batteryLevel,
    required this.lastUpdate,
    required this.alerts,
    required this.geofenceActive,
    required this.connectionStatus,
    this.incomingCall,
  });

  factory DeviceState.initial() {
    return DeviceState(
      childName: 'Bobo',
      location: LocationData(
        latitude: 37.7749,
        longitude: -122.4194,
        status: 'At Home',
      ),
      batteryLevel: 85,
      lastUpdate: DateTime.now(),
      alerts: [],
      geofenceActive: true,
      connectionStatus: ConnectionStatus.disconnected,
    );
  }

  factory DeviceState.fromJson(Map<String, dynamic> json) {
    return DeviceState(
      childName: json['childName'] ?? 'Bobo',
      location: LocationData.fromJson(json['location'] ?? {}),
      batteryLevel: json['batteryLevel'] ?? 0,
      lastUpdate: DateTime.parse(json['lastUpdate'] ?? DateTime.now().toIso8601String()),
      alerts: (json['alerts'] as List<dynamic>?)
              ?.map((a) => Alert.fromJson(a))
              .toList() ??
          [],
      geofenceActive: json['geofenceActive'] ?? false,
      connectionStatus: ConnectionStatus.values.firstWhere(
        (e) => e.name == json['connectionStatus'],
        orElse: () => ConnectionStatus.disconnected,
      ),
      incomingCall: json['incomingCall'] != null
          ? IncomingCall.fromJson(json['incomingCall'])
          : null,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'childName': childName,
      'location': location.toJson(),
      'batteryLevel': batteryLevel,
      'lastUpdate': lastUpdate.toIso8601String(),
      'alerts': alerts.map((a) => a.toJson()).toList(),
      'geofenceActive': geofenceActive,
      'connectionStatus': connectionStatus.name,
      'incomingCall': incomingCall?.toJson(),
    };
  }

  DeviceState copyWith({
    String? childName,
    LocationData? location,
    int? batteryLevel,
    DateTime? lastUpdate,
    List<Alert>? alerts,
    bool? geofenceActive,
    ConnectionStatus? connectionStatus,
    IncomingCall? incomingCall,
    bool clearIncomingCall = false,
  }) {
    return DeviceState(
      childName: childName ?? this.childName,
      location: location ?? this.location,
      batteryLevel: batteryLevel ?? this.batteryLevel,
      lastUpdate: lastUpdate ?? this.lastUpdate,
      alerts: alerts ?? this.alerts,
      geofenceActive: geofenceActive ?? this.geofenceActive,
      connectionStatus: connectionStatus ?? this.connectionStatus,
      incomingCall: clearIncomingCall ? null : (incomingCall ?? this.incomingCall),
    );
  }
}

class LocationData {
  final double latitude;
  final double longitude;
  final String status;

  LocationData({
    required this.latitude,
    required this.longitude,
    required this.status,
  });

  factory LocationData.fromJson(Map<String, dynamic> json) {
    return LocationData(
      latitude: json['latitude']?.toDouble() ?? 0.0,
      longitude: json['longitude']?.toDouble() ?? 0.0,
      status: json['status'] ?? 'Unknown',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'latitude': latitude,
      'longitude': longitude,
      'status': status,
    };
  }
}

class Alert {
  final String message;
  final DateTime timestamp;
  final AlertType type;
  final bool acknowledged;

  Alert({
    required this.message,
    required this.timestamp,
    required this.type,
    this.acknowledged = false,
  });

  factory Alert.fromJson(Map<String, dynamic> json) {
    return Alert(
      message: json['message'] ?? '',
      timestamp: DateTime.parse(json['timestamp'] ?? DateTime.now().toIso8601String()),
      type: AlertType.values.firstWhere(
        (e) => e.name == json['type'],
        orElse: () => AlertType.general,
      ),
      acknowledged: json['acknowledged'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'message': message,
      'timestamp': timestamp.toIso8601String(),
      'type': type.name,
      'acknowledged': acknowledged,
    };
  }
}

enum AlertType {
  comeHome,
  checkIn,
  general,
  emergency,
}

enum ConnectionStatus {
  connected,
  disconnected,
  connecting,
}
