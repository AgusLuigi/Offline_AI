#!/usr/bin/env python3
"""
Harness² Agent - Reviewer Role
Version: 1.0
Created: 04.12.2026

Rolle 10: Qualität & Check
- Logik prüfen
- Kriterien-Erfüllung validieren
- Schutzregeln überprüfen
- Bei Mängeln zurück an Programmierer oder CTO
"""

from typing import Dict, Any, List, Tuple
from pathlib import Path


class Reviewer:
    """
    Reviewer - Prüft Qualität und Erfüllung der Kriterien
    """
    
    def __init__(self, session_id: str = "default"):
        """
        Initialize the reviewer role
        
        Args:
            session_id: ID of the current session
        """
        self.session_id = session_id
        self.checks_passed = 0
        self.checks_failed = 0
        self.issues = []
        
    def check_logic(self, code_output: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Check code logic and structure
        
        Args:
            code_output: Output from programmer role
            
        Returns:
            (is_valid, issues)
        """
        issues = []
        
        required_components = [
            'DecisionTree',
            'MultiAgentPipeline',
            'SQLiteLogging',
            'SecurityChecks'
        ]
        
        output_str = str(code_output).lower()
        for component in required_components:
            if component.lower() not in output_str:
                issues.append(f"Missing component: {component}")
        
        return len(issues) == 0, issues
    
    def check_criteria(self, improvement: Dict[str, Any], criteria: List[str]) -> Tuple[bool, List[str]]:
        """
        Check if improvement satisfies all required criteria
        
        Args:
            improvement: The improvement to check
            criteria: List of required criteria
            
        Returns:
            (is_valid, issues)
        """
        issues = []
        
        for criterion in criteria:
            if criterion.lower() not in str(improvement).lower():
                issues.append(f"Criterion not satisfied: {criterion}")
        
        return len(issues) == 0, issues
    
    def check_protection_rules(self, output: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Check if protection rules are followed
        
        Args:
            output: Output from programmerrole
            
        Returns:
            (is_valid, issues)
        """
        issues = []
        
        protection_rules = [
            'backup_protection',
            'security_scanning',
            'recursion_protection',
            'fixpoint_protection'
        ]
        
        output_str = str(output)
        for rule in protection_rules:
            if rule.lower() not in output_str.lower():
                issues.append(f"Protection rule not found: {rule}")
        
        return len(issues) == 0, issues
    
    def validate_against_cto(self, programmer_output: Dict[str, Any], 
                            cto_specs: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate programmer output against CTO specifications
        
        Args:
            programmer_output: Output from programmer
            cto_specs: Specifications from CTO
            
        Returns:
            (is_valid, issues)
        """
        issues = []
        
        # Check tech stack compliance
        tech_stack = cto_specs.get('tech_stack', {})
        output_stack = programmer_output.get('tech_stack', {})
        
        for key, value in tech_stack.items():
            if output_stack.get(key) != value:
                issues.append(f"Tech stack mismatch: {key}")
        
        # Check security audit results
        security_audit = cto_specs.get('security_audit', {})
        if not security_audit.get('audit_passed', True):
            issues.append("Security audit failed")
        
        return len(issues) == 0, issues
    
    def check_loops(self, output: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Check for recursion loops that should be prevented
        
        Args:
            output: Code output
            
        Returns:
            (is_safe, issues)
        """
        issues = []
        
        # Check for forbidden recursion patterns
        output_str = str(output).lower()
        
        forbidden_patterns = [
            'self.*improve.*loop',
            'recursive.*harness.*call',
            'unbounded.*improvement.*cycle'
        ]
        
        import re
        for pattern in forbidden_patterns:
            if re.search(pattern, output_str):
                issues.append(f"Forbidden pattern detected: {pattern}")
        
        return len(issues) == 0, issues
    
    def run(self, programmer_output: Dict[str, Any], 
           cto_specs: Dict[str, Any],
           criteria: List[str]) -> Dict[str, Any]:
        """
        Execute the reviewer role
        
        Args:
            programmer_output: Output from programmer
            cto_specs: Specifications from CTO
            criteria: Required criteria
            
        Returns:
            Review results
        """
        print("=" * 60)
        print("Rolle 10: Reviewer (Qualität & Check)")
        print("=" * 60)
        
        all_issues = []
        
        # Check logic
        logic_ok, logic_issues = self.check_logic(programmer_output)
        all_issues.extend(logic_issues)
        self.checks_passed += logic_ok
        self.checks_failed += not logic_ok
        
        # Check criteria
        criteria_ok, criteria_issues = self.check_criteria(programmer_output, criteria)
        all_issues.extend(criteria_issues)
        self.checks_passed += criteria_ok
        self.checks_failed += not criteria_ok
        
        # Check protection rules
        protection_ok, protection_issues = self.check_protection_rules(programmer_output)
        all_issues.extend(protection_issues)
        self.checks_passed += protection_ok
        self.checks_failed += not protection_ok
        
        # Check against CTO specs
        cto_ok, cto_issues = self.validate_against_cto(programmer_output, cto_specs)
        all_issues.extend(cto_issues)
        self.checks_passed += cto_ok
        self.checks_failed += not cto_ok
        
        # Check recursion prevention
        recursion_ok, recursion_issues = self.check_loops(programmer_output)
        all_issues.extend(recursion_issues)
        self.checks_passed += recursion_ok
        self.checks_failed += not recursion_ok
        
        result = {
            'passed': len(all_issues) == 0,
            'checks_passed': self.checks_passed,
            'checks_failed': self.checks_failed,
            'issues': all_issues
        }
        
        print(f"Reviewer: {'PASSED' if result['passed'] else 'FAILED'} - "
              f"{self.checks_passed} checks, {self.checks_failed} issues")
        
        return result


if __name__ == "__main__":
    reviewer = Reviewer(session_id="session_001")
    
    programmer_output = {
        'tech_stack': {'core': 'Python 3.12+', 'database': 'SQLite'},
        'security_audit': {'audit_passed': True},
        'modules': ['harness_routing', 'harness_monitor']
    }
    
    cto_specs = {
        'tech_stack': {'core': 'Python 3.12+', 'database': 'SQLite'},
        'security_audit': {'audit_passed': True}
    }
    
    criteria = ['Backup-Schutz', 'Security-Checks', 'SQLite-Versionierung']
    
    result = reviewer.run(programmer_output, cto_specs, criteria)
    
    print()
    print("Reviewer Results:")
    print("-" * 40)
    print(f"Passed: {result['passed']}")
    print(f"Issues: {result['issues']}")
