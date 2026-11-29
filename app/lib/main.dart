import 'package:flutter/material.dart';
import 'screens/patient_screen.dart';
import 'screens/caregiver_screen.dart';

// TODO: Firebase.initializeApp(), auth (patient + caregiver share an account/device link).
void main() => runApp(const PillboxApp());

class PillboxApp extends StatelessWidget {
  const PillboxApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Smart Pillbox',
        theme: ThemeData(useMaterial3: true, textTheme: Typography.blackMountainView.apply(fontSizeFactor: 1.3)),
        home: const RoleGate(),
      );
}

class RoleGate extends StatelessWidget {
  const RoleGate({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
        body: Center(
          child: Column(mainAxisSize: MainAxisSize.min, children: [
            FilledButton(
              onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const PatientScreen())),
              child: const Padding(padding: EdgeInsets.all(20), child: Text('I am the patient')),
            ),
            const SizedBox(height: 24),
            OutlinedButton(
              onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const CaregiverScreen())),
              child: const Padding(padding: EdgeInsets.all(20), child: Text('I am a relative / caregiver')),
            ),
          ]),
        ),
      );
}
