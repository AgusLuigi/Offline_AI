#!/usr/bin/env python3
"""
Harness² Agent - CEO Role
Version: 1.0
Created: 04.12.2026

Rolle 7: Ziel & Rahmen
- Diagnose vom Harness übernehmen
- Zielrichtung & Prioritäten setzen
- Nutzeranfrage & Fixpunkte im Fokus halten
- Zielverwässerung verhindern
"""

from typing import Dict, Any, List
from pathlib import Path


class CEO:
    """
    Chef-Executive Officer - Setzt Zielrichtung und Prioritäten
    """
    
    def __init__(self, session_id: str = "default"):
        """
        Initialize the CEO role
        
        Args:
            session_id: ID of the current session
        """
        self.session_id = session_id
        self.target_direction = None
        self.priorities = []
        self.user_request = None
        self.fixpoints = [
            "8-Punkt-Bewertung",
            "Visualisierungen",
            "Backup-Schutz",
            "SQLite-Versionierung"
        ]
        
    def diagnose(self, harness_diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Receive diagnosis from Harness and translate to improvement task
        
        Args:
            harness_diagnosis: Diagnosis from Phase 6
            
        Returns:
            Improvement task for the team
        """
        # Extract key issues
        issues = harness_diagnosis.get('issues', [])
        weak_points = harness_diagnosis.get('weak_points', [])
        
        # Create clear improvement task
        task = {
            'session_id': self.session_id,
            'diagnosis_summary': {
                'issues_count': len(issues),
                'weak_points': weak_points
            },
            'improvement_task': self._translate_to_task(issues, weak_points),
            'fixpoints_protected': self.fixpoints,
            'priority_order': self._set_priorities(issues)
        }
        
        print("CEO: Diagnose empfangen - Auftrag formuliert")
        print(f"  Issues: {len(issues)}")
        print(f"  Prioritäten: {task['priority_order'][:3]}...")
        
        return task
    
    def _translate_to_task(self, issues: List[str], weak_points: List[str]) -> str:
        """Translate diagnosis to clear improvement task"""
        if not issues:
            return "Keine Verbesserung notwendig - System funktioniert ordnungsgemäß"
        
        return (
            f"Verbessere {len(weak_points)} Schwachstellen und bearbeite {len(issues)} "
            f"Fehlermeldungen gemäß Diagnosebericht."
        )
    
    def _set_priorities(self, issues: List[str]) -> List[str]:
        """Set priorities based on issue severity"""
        # Simple priority setting - could use more sophisticated logic
        priorities = []
        
        # Security issues first
        security_keywords = ['security', 'leak', 'blocked', 'unauthorized']
        for issue in issues:
            if any(kw in issue.lower() for kw in security_keywords):
                priorities.insert(0, issue)
        
        # Then others
        for issue in issues:
            if issue not in priorities:
                priorities.append(issue)
        
        return priorities
    
    def set_user_focus(self, user_request: str):
        """
        Set user request as primary focus
        
        Args:
            user_request: The original user request
        """
        self.user_request = user_request
        print(f"CEO: Fokus auf Nutzeranfrage gesetzt")
        
    def prevent_dilution(self, proposed_changes: List[str]) -> List[str]:
        """
        Check if changes dilute the original goal
        
        Args:
            proposed_changes: List of proposed changes
            
        Returns:
            Filtered list of changes that maintain focus
        """
        filtered = []
        
        for change in proposed_changes:
            # Check if change aligns with original goal
            if self.user_request and self._aligns_with_goal(change):
                filtered.append(change)
        
        # Always keep fixpoints protected
        for fixpoint in self.fixpoints:
            if any(fixpoint.lower() in change.lower() for change in filtered):
                continue
        
        return filtered
    
    def _aligns_with_goal(self, change: str) -> bool:
        """Check if a change aligns with the user's original goal"""
        if not self.user_request:
            return True
        
        change_lower = change.lower()
        goal_lower = self.user_request.lower()
        
        # Check for keyword overlap
        words = goal_lower.split()
        overlaps = sum(1 for word in words if word in change_lower and len(word) > 3)
        
        return overlaps > 0
    
    def run(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the CEO role
        
        Args:
            diagnosis: Diagnosis from Phase 6
            
        Returns:
            Improvement task for CTO/Programmer
        """
        print("=" * 60)
        print("Rolle 7: CEO (Ziel & Rahmen)")
        print("=" * 60)
        
        task = self.diagnose(diagnosis)
        
        return task


# Example usage
if __name__ == "__main__":
    ceo = CEO(session_id="session_001")
    
    # Simulated diagnosis from Harness
    diagnosis = {
        'issues': [
            'Fehler bei DB-Verbindung',
            'Language Model Eignung nicht geprüft',
            'Feedback-Schleife zu lang'
        ],
        'weak_points': [
            'Quellenqualität unzureichend',
            'Fallback zu allgemein',
            'Security-Prüfung unvollständig'
        ]
    }
    
    result = ceo.run(diagnosis)
    
    print()
    print("CEO Task:")
    print("-" * 40)
    for key, value in result.items():
        if key != 'diagnosis_summary':
            print(f"{key}: {value}")
