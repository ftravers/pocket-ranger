import 'package:flutter/foundation.dart';
import 'package:logging/logging.dart';
import '../models/device_state.dart';
import '../services/device_communication_service.dart';

/// Provider for managing device state and communication
class DeviceProvider with ChangeNotifier {
  final Logger _log = Logger('DeviceProvider');
  final DeviceCommunicationService _deviceService;

  DeviceState _state = DeviceState.initial();
  bool _isLoading = false;
  String? _errorMessage;

  DeviceProvider(this._deviceService) {
    _init();
  }

  DeviceState get state => _state;
  bool get isLoading => _isLoading;
  String? get errorMessage => _errorMessage;
  bool get isConnected => _deviceService.isConnected;

  void _init() {
    // Listen to device state updates
    _deviceService.deviceStateStream.listen(
      (newState) {
        _state = newState;
        _errorMessage = null;
        notifyListeners();
      },
      onError: (error) {
        _log.severe('Device state stream error: $error');
        _errorMessage = error.toString();
        notifyListeners();
      },
    );

    // Auto-connect on initialization
    connect();
  }

  Future<void> connect() async {
    if (_isLoading) return;

    _isLoading = true;
    _errorMessage = null;
    notifyListeners();

    try {
      final success = await _deviceService.connect();
      if (!success) {
        _errorMessage = 'Failed to connect to device';
        _log.warning(_errorMessage);
      } else {
        _log.info('Successfully connected to device');
      }
    } catch (e) {
      _errorMessage = 'Connection error: $e';
      _log.severe(_errorMessage);
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> disconnect() async {
    await _deviceService.disconnect();
    notifyListeners();
  }

  Future<void> sendAlert(String message, AlertType type) async {
    try {
      await _deviceService.sendAlert(message, type);
      _log.info('Alert sent: $message');
    } catch (e) {
      _errorMessage = 'Failed to send alert: $e';
      _log.severe(_errorMessage);
      notifyListeners();
    }
  }

  Future<void> updateGeofence(bool enabled) async {
    try {
      await _deviceService.updateGeofence(enabled);
      _log.info('Geofence updated: $enabled');
    } catch (e) {
      _errorMessage = 'Failed to update geofence: $e';
      _log.severe(_errorMessage);
      notifyListeners();
    }
  }

  Future<void> requestStatusUpdate() async {
    try {
      await _deviceService.requestStatusUpdate();
      _log.info('Status update requested');
    } catch (e) {
      _errorMessage = 'Failed to request status: $e';
      _log.severe(_errorMessage);
      notifyListeners();
    }
  }

  void answerCall() {
    if (_state.incomingCall != null) {
      _log.info('Call answered from ${_state.incomingCall!.callerName}');
      // Clear the incoming call
      _state = _state.copyWith(clearIncomingCall: true);
      notifyListeners();

      // TODO: Establish voice/video connection
      // For now, just simulate answering the call
    }
  }

  void declineCall() {
    if (_state.incomingCall != null) {
      _log.info('Call declined from ${_state.incomingCall!.callerName}');
      // Clear the incoming call
      _state = _state.copyWith(clearIncomingCall: true);
      notifyListeners();
    }
  }

  String getTimeSinceUpdate() {
    final diff = DateTime.now().difference(_state.lastUpdate);
    if (diff.inSeconds < 60) {
      return '${diff.inSeconds}s ago';
    } else if (diff.inMinutes < 60) {
      return '${diff.inMinutes}m ago';
    } else if (diff.inHours < 24) {
      return '${diff.inHours}h ago';
    } else {
      return '${diff.inDays}d ago';
    }
  }

  @override
  void dispose() {
    _deviceService.dispose();
    super.dispose();
  }
}
