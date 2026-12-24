#!/usr/bin/env python3
"""
Harness² Agent - CTO Role
Version: 1.0
Created: 04.12.2026

Rolle 8: Architektur & Security
- Technischen Zuschnitt definieren
- Schnittstellen festlegen
- Security/Schutz prüfen
- Modell/Tool-Einsatz optimieren
"""

from typing import Dict, Any, List, Tuple
from pathlib import Path
import re


class CTO:
    """
    Chief Technology Officer - Definiert Architektur und Security
    """
    
    def __init__(self, session_id: str = "default"):
        """
        Initialize the CTO role
        
        Args:
            session_id: ID of the current session
        """
        self.session_id = session_id
        self.architecture = None
        self.security_checks = []
        
    def define_tech_specs(self, ceo_task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Define technical specifications based on CEO task
        
        Args:
            ceo_task: Task from CEO role
            
        Returns:
            Technical specification document
        """
        specs = {
            'tech_stack': {
                'core': 'Python 3.12+',
                'database': 'SQLite',
                'orchestration': 'Multi-Agent Pipeline',
                'versioning': 'SQLite-based rotation'
            },
            'modules': ceo_task.get('diagnosis_summary', {}).get('weak_points', []),
            'interfaces': {
                'input': 'User request parsing',
                'output': 'Notebook improvement recommendations',
                'storage': 'SQLite + JSON logs'
            }
        }
        
        print("CTO: Technische Spezifikationen definiert")
        return specs
    
    def define_interfaces(self, tech_specs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Define module interfaces
        
        Args:
            tech_specs: Technical specifications
            
        Returns:
            Interface definitions
        """
        interfaces = {
            'module_interfaces': {
                'harness_start': {
                    'inputs': ['notebook_path'],
                    'outputs': ['session_info'],
                    'security': ['backup_protection']
                },
                'harness_monitor': {
                    'inputs': ['session_dir'],
                    'outputs': ['log_records'],
                    'security': ['data_scanning']
                },
                'harness_routing': {
                    'inputs': ['user_request'],
                    'outputs': ['routing_result'],
                    'security': ['source_validation']
                }
            },
            'security_interfaces': {
                'input_validation': True,
                'output_sanitization': True,
                'key_secret_protection': True
            }
        }
        
        print("CTO: Schnittstellen definiert")
        return interfaces
    
    def security_audit(self, architecture: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform security audit on architecture
        
        Args:
            architecture: Architecture definition
            
        Returns:
            Security audit results
        """
        security_issues = []
        protected_features = []
        
        # Check for known security patterns
        security_checks = [
            ('API Keys', r'sk-[a-zA-Z0-9]{20,}'),
            ('Secrets', r'(?i)secret[_-]?\s*[=:]?\s*\S+'),
            ('Passwords', r'(?i)password[_-]?\s*[=:]?\s*\S+'),
            ('Emails', r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            ('Credit Cards', r'\b\d{4}[-]?\d{4}[-]?\d{4}[-]?\d{4}\b'),
        ]
        
        architecture_str = str(architecture)
        for check_name, pattern in security_checks:
            matches = re.findall(pattern, architecture_str, re.IGNORECASE)
            if matches:
                security_issues.append({
                    'type': check_name,
                    'count': len(matches),
                    'samples': matches[:3]
                })
            else:
                protected_features.append(check_name)
        
        return {
            'security_issues': security_issues,
            'protected_features': protected_features,
            'audit_passed': len(security_issues) == 0
        }
    
    def model_selection(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Select appropriate models based on requirements
        
        Args:
            requirements: Task requirements
            
        Returns:
            Model selection recommendation
        """
        return {
            'text_tasks': {'model': 'claude-haiku-4-5-20251001', 'temperature': 0},
            'code_tasks': {'model': 'gpt-4o-mini', 'temperature': 0},
            'evaluation_tasks': {'model': 'claude-sonnet-4-5-20251001', 'temperature': 0},
            'fallback_model': {'model': 'claude-3-5-sonnet-latest', 'temperature': 0}
        }
    
    def validation_check(self, programmer_output: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate programmer output before reviewer check
        
        Args:
            programmer_output: Code/output from Programmer role
            
        Returns:
            (is_valid, issues_list)
        """
        issues = []
        
        # Check 1: Security
        security = self.security_audit(programmer_output)
        if not security['audit_passed']:
            issues.append(f"Security: {len(security['security_issues'])} potenzielle Probleme")
        
        # Check 2: Architecture compliance
        if 'architecture_violations' in programmer_output:
            issues.extend(programmer_output['architecture_violations'])
        
        # Check 3: Fixpoints preserved
        required_fixpoints = ['8-Punkt-Bewertung', 'Visualisierungen', 'Backup-Schutz']
        for fixpoint in required_fixpoints:
            if fixpoint.lower() not in str(programmer_output).lower():
                issues.append(f"Fixpoint violated: {fixpoint}")
        
        return len(issues) == 0, issues
    
    def run(self, ceo_task: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the CTO role
        
        Args:
            ceo_task: Task from CEO role
            
        Returns:
            Architectural specification and validation
        """
        print("=" * 60)
        print("Rolle 8: CTO (Architektur & Security)")
        print("=" * 60)
        
        tech_specs = self.define_tech_specs(ceo_task)
        interfaces = self.define_interfaces(tech_specs)
        audit = self.security_audit(interfaces)
        
        result = {
            'tech_stack': tech_specs,
            'interfaces': interfaces,
            'security_audit': audit,
            'model_selection': self.model_selection(ceo_task),
            'validation_passed': audit['audit_passed']
        }
        
        print(f"CTO: Architecture complete - Validation: {'PASSED' if audit['audit_passed'] else 'FAILED'}")
        
        return result


if __name__ == "__main__":
    cto = CTO(session_id="session_001")
    
    ceo_task = {
        'improvement_task': 'Verbessere Quellenqualität und Fallback-Mechanismus',
        'fixpoints_protected': ['8-Punkt-Bewertung', 'Visualisierungen']
    }
    
    result = cto.run(ceo_task)
    
    print()
    print("CTO Specification:")
    print("-" * 40)
    print(f"Validation: {result['validation_passed']}")
    print(f"Models: {result['model_selection']}")
