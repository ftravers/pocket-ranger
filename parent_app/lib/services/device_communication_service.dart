import '../models/device_state.dart';

/// Abstract interface for device communication
/// Can be implemented for Bluetooth (production) or QEMU socket (development)
abstract class DeviceCommunicationService {
  /// Connect to the device
  Future<bool> connect();

  /// Disconnect from the device
  Future<void> disconnect();

  /// Check if connected
  bool get isConnected;

  /// Stream of device state updates
  Stream<DeviceState> get deviceStateStream;

  /// Send an alert to the device
  Future<void> sendAlert(String message, AlertType type);

  /// Update geofence status
  Future<void> updateGeofence(bool enabled);

  /// Request device status update
  Future<void> requestStatusUpdate();

  /// Dispose resources
  void dispose();
}
