import 'package:flutter/material.dart';

/// Dashboard: adherence, per-compartment count + weight trend, alerts, schedule setup.
class CaregiverScreen extends StatelessWidget {
  const CaregiverScreen({super.key});
  @override
  Widget build(BuildContext context) => DefaultTabController(
        length: 3,
        child: Scaffold(
          appBar: AppBar(
            title: const Text('Caregiver'),
            bottom: const TabBar(tabs: [Tab(text: 'Adherence'), Tab(text: 'Compartments'), Tab(text: 'Alerts')]),
          ),
          body: const TabBarView(children: [
            Center(child: Text('Adherence chart (TODO)')),
            Center(child: Text('Compartment list + setup flow (TODO)')),
            Center(child: Text('Missed-dose / low-supply alerts (TODO)')),
          ]),
        ),
      );
}
