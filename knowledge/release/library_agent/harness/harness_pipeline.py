#!/usr/bin/env python3
"""
Harness² Main Pipeline
Version: 1.0
Created: 04.12.2026

Main orchestrator that coordinates all 12 phases of the Harness² system
"""

from pathlib import Path
from typing import Dict, Any, List, Optional

# Import all modules
from modules.harness_start import HarnessStartModule
from modules.harness_monitor import HarnessMonitorModule
from modules.harness_routing import DecisionTreeRouter
from modules.harness_cleanup import HarnessCleanupModule
from modules.harness_feedback import HarnessFeedbackModule
from modules.harness_diagnose import HarnessDiagnoseModule

# Import all agents
from agents.ceo_role import CEO
from agents.cto_role import CTO
from agents.programmer_role import Programmer
from agents.reviewer_role import Reviewer
from modules.harness_tester import HarnessTester


class HarnessPipeline:
    """Main pipeline orchestrator for Harness²"""
    
    def __init__(self, notebook_path: str, session_dir: Optional[str] = None):
        """
        Initialize the Harness² pipeline
        
        Args:
            notebook_path: Path to the notebook to process
            session_dir: Optional session directory path
        """
        self.notebook_path = Path(notebook_path)
        self.session_dir = Path(session_dir) if session_dir else None
        
        # Initialize modules
        self.start_module = None
        self.monitor_module = None
        self.router = DecisionTreeRouter()
        self.cleanup_module = None
        self.feedback_module = None
        self.diagnose_module = None
        self.tester = None
        
        # Initialize agents
        self.ceo = CEO()
        self.cto = CTO()
        self.programmer = None
        self.reviewer = Reviewer()
        
        # Pipeline state
        self.session_info = {}
        self.results = []
        
    def phase_1_start(self) -> Dict[str, Any]:
        """Phase 1: Start & Naming"""
        print("\n" + "=" * 60)
        print("PHASE 1: Start & Naming")
        print("=" * 60)
        
        self.start_module = HarnessStartModule(str(self.notebook_path))
        self.session_info = self.start_module.run()
        
        # Initialize session directory if not provided
        if not self.session_dir:
            self.session_dir = Path(self.session_info['session_dir'])
        
        return self.session_info
    
    def phase_2_monitor(self) -> Dict[str, Any]:
        """Phase 2: Augen, Arme & Logging"""
        print("\n" + "=" * 60)
        print("PHASE 2: Augen, Arme & Logging")
        print("=" * 60)
        
        self.monitor_module = HarnessMonitorModule(self.session_dir)
        return self.monitor_module.run()
    
    def phase_3_routing(self, user_request: str) -> Dict[str, Any]:
        """Phase 3: Decision Tree & Routing"""
        print("\n" + "=" * 60)
        print("PHASE 3: Decision Tree & Routing")
        print("=" * 60)
        
        return self.router.route(user_request)
    
    def phase_4_cleanup(self) -> Dict[str, Any]:
        """Phase 4: Abschluss & Aufräumen"""
        print("\n" + "=" * 60)
        print("PHASE 4: Abschluss & Aufräumen (Beine)")
        print("=" * 60)
        
        self.cleanup_module = HarnessCleanupModule(self.session_dir)
        return self.cleanup_module.run(
            self.notebook_path,
            {'cells': [], 'metadata': {}}
        )
    
    def phase_5_feedback(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 5: Multi-Turn Feedback"""
        print("\n" + "=" * 60)
        print("PHASE 5: Multi-Turn Feedback")
        print("=" * 60)
        
        self.feedback_module = HarnessFeedbackModule(self.session_dir)
        
        model_reports = [
            {'model': 'claude-haiku', 'score': 0.85, 'task_type': 'general'},
            {'model': 'gpt-4o-mini', 'score': 0.92, 'task_type': 'code'}
        ]
        
        return self.feedback_module.run(response, model_reports)
    
    def phase_6_diagnose(self, target: Dict[str, Any], 
                        actual: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 6: Diagnose & Optimierung"""
        print("\n" + "=" * 60)
        print("PHASE 6: Diagnose & Optimierung")
        print("=" * 60)
        
        self.diagnose_module = HarnessDiagnoseModule(self.session_dir)
        return self.diagnose_module.run(target, actual)
    
    def phase_7_ceo(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 7: CEO - Ziel & Rahmen"""
        print("\n" + "=" * 60)
        print("Rolle 7: CEO (Ziel & Rahmen)")
        print("=" * 60)
        
        return self.ceo.run(diagnosis)
    
    def phase_8_cto(self, ceo_task: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 8: CTO - Architektur & Security"""
        print("\n" + "=" * 60)
        print("Rolle 8: CTO (Architektur & Security)")
        print("=" * 60)
        
        return self.cto.run(ceo_task)
    
    def phase_9_programmer(self, cto_specs: Dict[str, Any],
                          notebook_path: Path) -> Dict[str, Any]:
        """Phase 9: Programmer - Code & Implementation"""
        print("\n" + "=" * 60)
        print("Rolle 9: Programmierer (Code & Implementation)")
        print("=" * 60)
        
        self.programmer = Programmer(self.session_dir)
        return self.programmer.run(cto_specs, notebook_path)
    
    def phase_10_reviewer(self, programmer_output: Dict[str, Any],
                         cto_specs: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 10: Reviewer - Qualität & Check"""
        print("\n" + "=" * 60)
        print("Rolle 10: Reviewer (Qualität & Check)")
        print("=" * 60)
        
        criteria = ['Backup-Schutz', 'Security-Checks', 'SQLite-Versionierung']
        return self.reviewer.run(programmer_output, cto_specs, criteria)
    
    def phase_11_tester(self, improvement: Dict[str, Any],
                       version_data: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 11: Tester & SQLite-Rotation"""
        print("\n" + "=" * 60)
        print("PHASE 11: Tester & SQLite-Rotation")
        print("=" * 60)
        
        self.tester = HarnessTester(self.session_dir)
        return self.tester.run(self.notebook_path, improvement, version_data)
    
    def run_pipeline(self, user_request: str) -> Dict[str, Any]:
        """
        Run the complete Harness² pipeline
        
        Args:
            user_request: User's request/input
            
        Returns:
            Final results
        """
        print("\n" + "=" * 60)
        print("HARNES² - FULL PIPELINE EXECUTION")
        print("=" * 60)
        
        # Phase 1-3: Initial setup and routing
        session_info = self.phase_1_start()
        self.phase_2_monitor()
        routing_result = self.phase_3_routing(user_request)
        
        # Determine target vs actual for diagnosis
        target = {
            'quality_score': 0.9,
            'security_score': 0.95
        }
        actual = {
            'quality_score': 0.85,
            'security_score': 0.92
        }
        
        # Phase 6: Diagnose
        diagnosis = self.phase_6_diagnose(target, actual)
        
        # Phases 7-10: Agent pipeline
        ceo_task = self.phase_7_ceo(diagnosis)
        cto_specs = self.phase_8_cto(ceo_task)
        programmer_output = self.phase_9_programmer(cto_specs, self.notebook_path)
        reviewer_result = self.phase_10_reviewer(programmer_output, cto_specs)
        
        # Phase 4 & 11: Cleanup and testing
        if reviewer_result['passed']:
            cleanup_result = self.phase_4_cleanup()
            version_data = {
                'version_number': 1,
                'quality_score': 0.85,
                'security_score': 0.92,
                'comment': 'Pipeline complete'
            }
            test_result = self.phase_11_tester(
                programmer_output.get('result', {}), version_data
            )
        else:
            cleanup_result = None
            test_result = None
        
        # Build final result
        final_result = {
            'session_info': session_info,
            'routing_result': routing_result,
            'diagnosis': diagnosis,
            'ceo_task': ceo_task,
            'cto_specs': cto_specs,
            'programmer_output': programmer_output,
            'reviewer_result': reviewer_result,
            'cleanup_result': cleanup_result,
            'tester_result': test_result,
            'pipeline_complete': True
        }
        
        print("\n" + "=" * 60)
        print("PIPELINE COMPLETE")
        print("=" * 60)
        
        return final_result


# Example usage
if __name__ == "__main__":
    # Initialize pipeline
    notebook_path = "D:/Benutzern/Desktop/GITHUB/Offline_AI/test_notebook.ipynb"
    
    # Create test notebook if it doesn't exist
    test_dir = Path(notebook_path).parent
    test_dir.mkdir(parents=True, exist_ok=True)
    if not Path(notebook_path).exists():
        with open(notebook_path, "w") as f:
            f.write('{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":4}')
    
    pipeline = HarnessPipeline(notebook_path)
    
    # Run pipeline
    user_request = "Analysiere Python-Code und verbessere die Quellenqualität"
    results = pipeline.run_pipeline(user_request)
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    print(f"Pipeline Complete: {results['pipeline_complete']}")
    print(f"Review Passed: {results['reviewer_result']['passed']}")
