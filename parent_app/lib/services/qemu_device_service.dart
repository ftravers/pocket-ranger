import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'package:logging/logging.dart';
import '../models/device_state.dart';
import 'device_communication_service.dart';

/// QEMU-based device communication for development/emulation
/// Communicates via shared state file and Unix socket
class QemuDeviceService implements DeviceCommunicationService {
  final Logger _log = Logger('QemuDeviceService');

  static const String _stateFilePath = '/tmp/pocket_ranger_state.json';
  static const String _commandFilePath = '/tmp/pocket_ranger_commands.json';

  final _stateController = StreamController<DeviceState>.broadcast();
  Timer? _pollTimer;
  bool _isConnected = false;
  DeviceState _lastState = DeviceState.initial();

  QemuDeviceService() {
    _initializeStateFile();
  }

  void _initializeStateFile() {
    try {
      final file = File(_stateFilePath);
      if (!file.existsSync()) {
        // Create initial state file
        file.writeAsStringSync(jsonEncode(_lastState.toJson()));
        _log.info('Created initial state file at $_stateFilePath');
      } else {
        // Load existing state
        final content = file.readAsStringSync();
        _lastState = DeviceState.fromJson(jsonDecode(content));
        _log.info('Loaded existing state from $_stateFilePath');
      }
    } catch (e) {
      _log.warning('Failed to initialize state file: $e');
    }
  }

  @override
  Future<bool> connect() async {
    if (_isConnected) return true;

    try {
      // Check if QEMU is running by checking if state file exists
      final stateFile = File(_stateFilePath);
      if (!stateFile.existsSync()) {
        _log.warning('State file not found. Is QEMU running?');
        return false;
      }

      _isConnected = true;
      _log.info('Connected to QEMU device service');

      // Start polling for state updates
      _pollTimer = Timer.periodic(
        const Duration(milliseconds: 500),
        (_) => _pollState(),
      );

      // Emit initial state
      _stateController.add(_lastState.copyWith(
        connectionStatus: ConnectionStatus.connected,
      ));

      return true;
    } catch (e) {
      _log.severe('Failed to connect: $e');
      return false;
    }
  }

  @override
  Future<void> disconnect() async {
    _pollTimer?.cancel();
    _pollTimer = null;
    _isConnected = false;
    _log.info('Disconnected from QEMU device service');

    _stateController.add(_lastState.copyWith(
      connectionStatus: ConnectionStatus.disconnected,
    ));
  }

  @override
  bool get isConnected => _isConnected;

  @override
  Stream<DeviceState> get deviceStateStream => _stateController.stream;

  void _pollState() async {
    try {
      final file = File(_stateFilePath);
      if (!file.existsSync()) {
        _log.warning('State file disappeared. Device disconnected?');
        if (_isConnected) {
          await disconnect();
        }
        return;
      }

      final content = file.readAsStringSync();
      final newState = DeviceState.fromJson(jsonDecode(content));

      // Only emit if state changed
      if (_hasStateChanged(_lastState, newState)) {
        _lastState = newState.copyWith(
          connectionStatus: ConnectionStatus.connected,
        );
        _stateController.add(_lastState);
        _log.fine('State updated');
      }
    } catch (e) {
      _log.warning('Failed to poll state: $e');
    }
  }

  bool _hasStateChanged(DeviceState old, DeviceState newState) {
    return old.batteryLevel != newState.batteryLevel ||
        old.location.latitude != newState.location.latitude ||
        old.location.longitude != newState.location.longitude ||
        old.location.status != newState.location.status ||
        old.geofenceActive != newState.geofenceActive ||
        old.alerts.length != newState.alerts.length;
  }

  @override
  Future<void> sendAlert(String message, AlertType type) async {
    if (!_isConnected) {
      _log.warning('Cannot send alert: not connected');
      return;
    }

    try {
      final alert = Alert(
        message: message,
        timestamp: DateTime.now(),
        type: type,
      );

      // Add to local state
      final newAlerts = [..._lastState.alerts, alert];
      _lastState = _lastState.copyWith(alerts: newAlerts);

      // Write command to file for Python viewer to process
      final command = {
        'type': 'send_alert',
        'alert': alert.toJson(),
        'timestamp': DateTime.now().toIso8601String(),
      };

      final commandFile = File(_commandFilePath);
      commandFile.writeAsStringSync(jsonEncode(command));
      _log.info('Sent alert: $message');

      // Update state file
      final stateFile = File(_stateFilePath);
      stateFile.writeAsStringSync(jsonEncode(_lastState.toJson()));

      // Emit updated state
      _stateController.add(_lastState);
    } catch (e) {
      _log.severe('Failed to send alert: $e');
    }
  }

  @override
  Future<void> updateGeofence(bool enabled) async {
    if (!_isConnected) {
      _log.warning('Cannot update geofence: not connected');
      return;
    }

    try {
      _lastState = _lastState.copyWith(geofenceActive: enabled);

      // Write command
      final command = {
        'type': 'update_geofence',
        'enabled': enabled,
        'timestamp': DateTime.now().toIso8601String(),
      };

      final commandFile = File(_commandFilePath);
      commandFile.writeAsStringSync(jsonEncode(command));
      _log.info('Updated geofence: $enabled');

      // Update state file
      final stateFile = File(_stateFilePath);
      stateFile.writeAsStringSync(jsonEncode(_lastState.toJson()));

      // Emit updated state
      _stateController.add(_lastState);
    } catch (e) {
      _log.severe('Failed to update geofence: $e');
    }
  }

  @override
  Future<void> requestStatusUpdate() async {
    if (!_isConnected) {
      _log.warning('Cannot request status: not connected');
      return;
    }

    try {
      final command = {
        'type': 'request_status',
        'timestamp': DateTime.now().toIso8601String(),
      };

      final commandFile = File(_commandFilePath);
      commandFile.writeAsStringSync(jsonEncode(command));
      _log.info('Requested status update');
    } catch (e) {
      _log.severe('Failed to request status: $e');
    }
  }

  /// Send button press command to QEMU device
  /// [button] should be 'up', 'down', or 'select'
  /// [device] should be 'ranger' (Pocket Ranger) or 'relay' (Ranger Relay)
  Future<void> sendButtonPress(String button, {String device = 'relay'}) async {
    if (!_isConnected) {
      _log.warning('Cannot send button press: not connected');
      return;
    }

    try {
      final command = {
        'type': 'button_press',
        'button': button,
        'device': device,
        'timestamp': DateTime.now().toIso8601String(),
      };

      final commandFile = File(_commandFilePath);
      commandFile.writeAsStringSync(jsonEncode(command));
      _log.info('Sent button press: $button on $device');
    } catch (e) {
      _log.severe('Failed to send button press: $e');
    }
  }

  @override
  void dispose() {
    _pollTimer?.cancel();
    _stateController.close();
    _log.info('Disposed QEMU device service');
  }
}
