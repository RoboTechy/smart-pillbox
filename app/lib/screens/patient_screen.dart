import 'package:flutter/material.dart';

/// Large text, minimal depth: today's schedule + one big confirm button.
class PatientScreen extends StatelessWidget {
  const PatientScreen({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Today')),
        body: Padding(
          padding: const EdgeInsets.all(24),
          child: Column(children: [
            const Expanded(child: Center(child: Text('No doses loaded yet'))), // TODO: Firestore stream
            SizedBox(
              width: double.infinity,
              height: 96,
              child: FilledButton(onPressed: () {/* TODO: write confirm event */}, child: const Text('I took it')),
            ),
          ]),
        ),
      );
}
