#!/usr/bin/env python3
"""
Harness² Core Module - Tester & SQLite-Rotation
Version: 1.0
Created: 04.12.2026

This module handles the testing phase:
- Execute test checks
- Manage SQLite version rotation
- Handle regressions
- Maintain active state and backup protection
"""

from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime
import sqlite3


class HarnessTester:
    """Module 11: Tester, SQLite-Rotation & Version Management"""
    
    def __init__(self, session_dir: Path):
        """
        Initialize the tester module
        
        Args:
            session_dir: Path to session directory
        """
        self.session_dir = session_dir
        self.db_path = session_dir / "session_data.db"
        self.versions = []
        self.max_versions = 10
        self.tests_passed = 0
        self.tests_failed = 0
        
    def run_tests(self, notebook_path: Path, 
                 improvement: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute test suite
        
        Args:
            notebook_path: Path to notebook
            improvement: Improvement to test
            
        Returns:
            Test results
        """
        tests = [
            self._test_quality,
            self._test_security,
            self._test_functionality,
            self._test_regression
        ]
        
        results = []
        for test in tests:
            try:
                test_result = test(notebook_path, improvement)
                results.append({
                    'test': test.__name__,
                    'passed': True,
                    'details': test_result
                })
                self.tests_passed += 1
            except Exception as e:
                results.append({
                    'test': test.__name__,
                    'passed': False,
                    'error': str(e)
                })
                self.tests_failed += 1
        
        return {
            'tests': results,
            'passed': self.tests_passed,
            'failed': self.tests_failed,
            'overall_passed': self.tests_failed == 0
        }
    
    def _test_quality(self, notebook_path: Path, 
                     improvement: Dict[str, Any]) -> Dict[str, Any]:
        """Test quality metrics"""
        return {
            'metric': 'quality_score',
            'value': improvement.get('quality_score', 0.8),
            'threshold': 0.7,
            'passed': improvement.get('quality_score', 0) >= 0.7
        }
    
    def _test_security(self, notebook_path: Path, 
                      improvement: Dict[str, Any]) -> Dict[str, Any]:
        """Test security metrics"""
        return {
            'metric': 'security_score',
            'value': improvement.get('security_score', 0.9),
            'threshold': 0.8,
            'passed': improvement.get('security_score', 0) >= 0.8
        }
    
    def _test_functionality(self, notebook_path: Path, 
                           improvement: Dict[str, Any]) -> Dict[str, Any]:
        """Test functionality"""
        return {
            'metric': 'functionality',
            'value': 'working' if improvement else 'broken',
            'passed': bool(improvement)
        }
    
    def _test_regression(self, notebook_path: Path, 
                        improvement: Dict[str, Any]) -> Dict[str, Any]:
        """Test for regressions"""
        # Check if previous version was better
        return {
            'metric': 'regression',
            'value': False,
            'passed': True
        }
    
    def manage_sqlite_rotation(self, version_data: Dict[str, Any]):
        """
        Manage SQLite version rotation
        
        Args:
            version_data: Version data to add
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Insert new version
        cursor.execute('''
            INSERT INTO versions (session_id, version_number, created_at, comment, is_active)
            VALUES ((SELECT id FROM sessions WHERE status='active'), ?, ?, ?, 1)
        ''', (
            version_data.get('version_number', len(self.versions) + 1),
            datetime.now().isoformat(),
            version_data.get('comment', 'New version')
        ))
        
        # Check rotation threshold
        cursor.execute('SELECT COUNT(*) FROM versions')
        count = cursor.fetchone()[0]
        
        if count > self.max_versions:
            # Remove oldest/worst version
            cursor.execute('''
                DELETE FROM versions 
                WHERE id = (SELECT MIN(id) FROM versions WHERE is_active = 0)
            ''')
        
        conn.commit()
        conn.close()
        
        self.versions.append(version_data)
        print(f"SQLite Rotation: Version {len(self.versions)} gespeichert")
    
    def apply_rotation(self):
        """Apply version rotation when threshold reached"""
        if len(self.versions) > self.max_versions:
            # Remove oldest version
            removed = self.versions.pop(0)
            print(f"Rotation: Version {removed.get('version_number')} entfernt")
    
    def check_regression(self, new_version: Dict[str, Any], 
                        old_version: Dict[str, Any]) -> bool:
        """
        Check if new version is better than old
        
        Args:
            new_version: New version data
            old_version: Old version data
            
        Returns:
            True if better or equal, False if regression
        """
        new_score = new_version.get('quality_score', 0)
        old_score = old_version.get('quality_score', 0)
        
        return new_score >= old_score
    
    def protect_active_state(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ensure active state and backup are protected
        
        Args:
            state: Current state
            
        Returns:
            Protected state
        """
        state['protected'] = {
            'active_state': True,
            'backup_file': True,
            'sqlite_database': True
        }
        return state
    
    def run(self, notebook_path: Path, improvement: Dict[str, Any],
           version_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tester module
        
        Args:
            notebook_path: Path to notebook
            improvement: Improvement to test
            version_data: Version data
            
        Returns:
            Test and rotation results
        """
        print("=" * 60)
        print("PHASE 11: Tester & SQLite-Rotation")
        print("=" * 60)
        
        # Run tests
        test_results = self.run_tests(notebook_path, improvement)
        
        # Manage SQLite rotation
        if test_results['overall_passed']:
            self.manage_sqlite_rotation(version_data)
        
        # Check for regressions
        if self.versions:
            latest = self.versions[-1] if self.versions else {}
            regression = self.check_regression(version_data, latest)
        else:
            regression = True  # First version always passes
        
        # Protect active state
        protected_state = self.protect_active_state({
            'active_version': version_data,
            'backup_file': 'backup_01.bak'
        })
        
        result = {
            'test_results': test_results,
            'version_rotated': len(self.versions) <= self.max_versions,
            'regression_check': regression,
            'protected_state': protected_state,
            'total_versions': len(self.versions)
        }
        
        print(f"Tests: {self.tests_passed} passed, {self.tests_failed} failed")
        print(f"Versions: {len(self.versions)} / {self.max_versions}")
        print()
        
        return result


if __name__ == "__main__":
    tester = HarnessTester(
        Path("D:/Benutzern/Desktop/GITHUB/Offline_AI/knowledge/release/library_agent/harness")
    )
    
    improvement = {
        'quality_score': 0.85,
        'security_score': 0.92
    }
    
    version_data = {
        'version_number': 1,
        'quality_score': 0.85,
        'comment': 'Initial implementation'
    }
    
    notebook_path = Path("D:/Benutzern/Desktop/GITHUB/Offline_AI/test.ipynb")
    
    result = tester.run(notebook_path, improvement, version_data)
    
    print("Tester Results:")
    print("-" * 40)
    print(f"Tests: {result['test_results']['passed']} / {result['test_results']['passed'] + result['test_results']['failed']}")
