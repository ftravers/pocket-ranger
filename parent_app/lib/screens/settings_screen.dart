import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/device_provider.dart';

class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Settings'),
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
      ),
      body: Consumer<DeviceProvider>(
        builder: (context, provider, child) {
          final state = provider.state;

          return ListView(
            padding: const EdgeInsets.all(16.0),
            children: [
              const Text(
                'Device Settings',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Card(
                child: Column(
                  children: [
                    SwitchListTile(
                      title: const Text('Geofence Monitoring'),
                      subtitle: Text(
                        state.geofenceActive
                            ? 'You will be notified if ${state.childName} leaves the safe zone'
                            : 'Geofence monitoring is disabled',
                      ),
                      value: state.geofenceActive,
                      onChanged: (value) async {
                        await provider.updateGeofence(value);
                        if (context.mounted) {
                          ScaffoldMessenger.of(context).showSnackBar(
                            SnackBar(
                              content: Text(
                                value
                                    ? 'Geofence monitoring enabled'
                                    : 'Geofence monitoring disabled',
                              ),
                              backgroundColor:
                                  value ? Colors.green : Colors.orange,
                            ),
                          );
                        }
                      },
                      secondary: Icon(
                        Icons.fence,
                        color: state.geofenceActive
                            ? Colors.green
                            : Colors.grey,
                      ),
                    ),
                    const Divider(),
                    ListTile(
                      leading: const Icon(Icons.child_care, color: Colors.blue),
                      title: const Text('Child Name'),
                      subtitle: Text(state.childName),
                      trailing: const Icon(Icons.edit),
                      onTap: () {
                        // TODO: Implement name editing
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: Text('Name editing coming soon'),
                          ),
                        );
                      },
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),
              const Text(
                'Connection',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Card(
                child: Column(
                  children: [
                    ListTile(
                      leading: Icon(
                        provider.isConnected
                            ? Icons.bluetooth_connected
                            : Icons.bluetooth_disabled,
                        color: provider.isConnected
                            ? Colors.green
                            : Colors.red,
                      ),
                      title: const Text('Device Connection'),
                      subtitle: Text(
                        provider.isConnected
                            ? 'Connected to ${state.childName}\'s device'
                            : 'Not connected',
                      ),
                      trailing: ElevatedButton(
                        onPressed: provider.isConnected
                            ? () => provider.disconnect()
                            : () => provider.connect(),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: provider.isConnected
                              ? Colors.red
                              : Colors.green,
                          foregroundColor: Colors.white,
                        ),
                        child: Text(
                          provider.isConnected ? 'Disconnect' : 'Connect',
                        ),
                      ),
                    ),
                    const Divider(),
                    ListTile(
                      leading: Icon(
                        Icons.battery_full,
                        color: _getBatteryColor(state.batteryLevel),
                      ),
                      title: const Text('Device Battery'),
                      subtitle: Text(
                        '${state.batteryLevel}% remaining',
                      ),
                      trailing: Text(
                        '${state.batteryLevel}%',
                        style: TextStyle(
                          fontSize: 18,
                          fontWeight: FontWeight.bold,
                          color: _getBatteryColor(state.batteryLevel),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),
              const Text(
                'About',
                style: TextStyle(
                  fontSize: 24,
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 16),
              Card(
                child: Column(
                  children: [
                    const ListTile(
                      leading: Icon(Icons.info_outline, color: Colors.blue),
                      title: Text('App Version'),
                      subtitle: Text('1.0.0'),
                    ),
                    const Divider(),
                    ListTile(
                      leading: const Icon(Icons.code, color: Colors.blue),
                      title: const Text('Development Mode'),
                      subtitle: const Text('QEMU Emulator Connected'),
                      trailing: Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 8,
                          vertical: 4,
                        ),
                        decoration: BoxDecoration(
                          color: Colors.orange.shade100,
                          borderRadius: BorderRadius.circular(4),
                        ),
                        child: const Text(
                          'DEV',
                          style: TextStyle(
                            color: Colors.orange,
                            fontWeight: FontWeight.bold,
                            fontSize: 12,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 32),
              const Center(
                child: Text(
                  'Pocket Ranger Parent App',
                  style: TextStyle(
                    fontSize: 16,
                    color: Colors.grey,
                  ),
                ),
              ),
              const SizedBox(height: 8),
              const Center(
                child: Text(
                  'Keep your child safe with real-time tracking',
                  style: TextStyle(
                    fontSize: 14,
                    color: Colors.grey,
                  ),
                  textAlign: TextAlign.center,
                ),
              ),
            ],
          );
        },
      ),
    );
  }

  Color _getBatteryColor(int level) {
    if (level > 50) return Colors.green;
    if (level > 20) return Colors.orange;
    return Colors.red;
  }
}
