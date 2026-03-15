/// Model representing an incoming call from the child's device
class IncomingCall {
  final String callerId;
  final String callerName;
  final CallType type;
  final DateTime timestamp;

  IncomingCall({
    required this.callerId,
    required this.callerName,
    required this.type,
    required this.timestamp,
  });

  factory IncomingCall.fromJson(Map<String, dynamic> json) {
    return IncomingCall(
      callerId: json['callerId'] ?? 'unknown',
      callerName: json['callerName'] ?? 'Bobo',
      type: CallType.values.firstWhere(
        (e) => e.name == json['type'],
        orElse: () => CallType.dad,
      ),
      timestamp: DateTime.parse(
        json['timestamp'] ?? DateTime.now().toIso8601String(),
      ),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'callerId': callerId,
      'callerName': callerName,
      'type': type.name,
      'timestamp': timestamp.toIso8601String(),
    };
  }
}

enum CallType {
  dad,
  mom,
  emergency,
}
