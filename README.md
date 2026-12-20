# Emergency Blood Donor Allocation System (Python)

A terminal-based Emergency Blood Donor Allocation System developed in Python to streamline donor screening, prioritize compatible matches, and coordinate multi-city blood requests across Pakistan (Karachi, Hyderabad, Sukkur, Multan, and Lahore).

## Key Features
- **Input & Medical Screening:** Validates 13-digit CNICs, 11-digit Pakistani mobile numbers, safe donor age (18–60), weight (≥50 kg), and gender-specific recovery gaps (90 days male / 120 days female).
- **Blood Compatibility Matrix:** Verifies safe ABO/Rh transfusions using dictionary-based set lookups.
- **Custom Priority Ranking:** Scores local donors based on blood match, city proximity, emergency urgency, and recovery buffer, ranked via a custom nested-loop Bubble Sort.
- **Recursive Regional Search:** Automatically expands searches across neighboring cities via recursion when local supply falls short.
- **Persistent Storage & Admin Panel:** Saves donor and rejection records permanently in `donors.txt` and `rejections.txt`, complete with a password-protected Admin Panel.

## How to Run
1. Clone or download this repository.
2. Run the script in your terminal:
   ```bash
   python Blood_donor_system.py
   ```
