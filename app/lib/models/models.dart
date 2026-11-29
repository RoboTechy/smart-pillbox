// Firestore data model (proposed). Paths:
//   devices/{deviceId}/compartments/{slot}
//   devices/{deviceId}/readings/{autoId}
//   devices/{deviceId}/alerts/{autoId}
//   devices/{deviceId}/contacts/{autoId}

class Compartment {
  final int slot;
  final String medicationName;
  final double unitWeightG;
  final int tabletsLoaded;
  final int estCount;
  final int lowThreshold;
  final List<String> schedule; // "HH:mm" local times

  Compartment({
    required this.slot,
    required this.medicationName,
    required this.unitWeightG,
    required this.tabletsLoaded,
    required this.estCount,
    required this.lowThreshold,
    required this.schedule,
  });

  factory Compartment.fromMap(int slot, Map<String, dynamic> m) => Compartment(
        slot: slot,
        medicationName: m['medication_name'] ?? '',
        unitWeightG: (m['unit_weight_g'] ?? 0).toDouble(),
        tabletsLoaded: m['tablets_loaded'] ?? 0,
        estCount: m['est_count'] ?? 0,
        lowThreshold: m['low_threshold'] ?? 5,
        schedule: List<String>.from(m['schedule'] ?? const []),
      );

  Map<String, dynamic> toMap() => {
        'medication_name': medicationName,
        'unit_weight_g': unitWeightG,
        'tablets_loaded': tabletsLoaded,
        'est_count': estCount,
        'low_threshold': lowThreshold,
        'schedule': schedule,
      };
}

enum ReadingEvent { removed, opened, unstable }

class Reading {
  final DateTime ts;
  final int slot;
  final double weightG;
  final int estCount;
  final bool stable;
  final ReadingEvent event;
  Reading(this.ts, this.slot, this.weightG, this.estCount, this.stable, this.event);
}
