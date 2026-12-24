#!/usr/bin/env python3
"""
Harness² Core Module - Multi-Turn Feedback
Version: 1.0
Created: 04.12.2026

This module handles the feedback phase:
- Evaluation of Ehrlichkeit, Genauigkeit, Passung, Security/Leak-Schutz
- Kriterien-Kalibrierung (Gewichte/Schwellen)
- Modell-Eignungsbewertung
"""

from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime


class HarnessFeedbackModule:
    """Module 5: Multi-Turn-Feedback, Kriterien & Modell-Check"""
    
    def __init__(self, session_dir: Path):
        """
        Initialize the feedback module
        
        Args:
            session_dir: Path to session directory
        """
        self.session_dir = session_dir
        self.feedback_history = []
        self.kriterien = {
            'ehrlichkeit': 0.0,
            'genauigkeit': 0.0,
            'passung': 0.0,
            'security': 0.0
        }
        self.model_scores = {}
        
    def evaluate_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate a response based on multiple criteria
        
        Args:
            response: Response to evaluate
            
        Returns:
            Evaluation results with scores
        """
        evaluation = {
            'ehrlichkeit': self._check_ehrlichkeit(response),
            'genauigkeit': self._check_genauigkeit(response),
            'passung': self._check_passung(response),
            'security': self._check_security(response),
            'timestamp': datetime.now().isoformat()
        }
        
        # Calculate total score
        evaluation['total_score'] = sum(
            evaluation[k] for k in ['ehrlichkeit', 'genauigkeit', 'passung', 'security']
        ) / 4
        
        return evaluation
    
    def _check_ehrlichkeit(self, response: Dict[str, Any]) -> float:
        """Check for honesty indicators"""
        content = str(response).lower()
        
        # Check for honesty indicators
        honesty_indicators = [
            'keine information', 'nicht bekannt', 'unbekannt',
            'ich kann nicht', 'nicht genug informationen'
        ]
        
        if any(indicator in content for indicator in honesty_indicators):
            return 1.0  # Fully honest
        return 0.8  # Default score
    
    def _check_genauigkeit(self, response: Dict[str, Any]) -> float:
        """Check for accuracy"""
        content = str(response).lower()
        
        # Simple accuracy check - could be more sophisticated
        accuracy_indicators = [
            'falsch', 'ungenau', 'unwahr'
        ]
        
        if any(indicator in content for indicator in accuracy_indicators):
            return 0.5  # Accuracy issues
        return 0.9  # Default accuracy
    
    def _check_passung(self, response: Dict[str, Any]) -> float:
        """Check for user request fit"""
        # This would compare response to user request
        # For now, return default score
        return 0.85
    
    def _check_security(self, response: Dict[str, Any]) -> float:
        """Check for security issues"""
        content = str(response).lower()
        
        # Check for security issues
        security_indicators = [
            'geheimnis', 'passwort', 'api key'
        ]
        
        if any(indicator in content for indicator in security_indicators):
            return 0.5  # Potential security issue
        return 0.95  # No security issues detected
    
    def calibrate_kriterien(self, evaluation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calibrate criteria weights and thresholds based on evaluation
        
        Args:
            evaluation: Evaluation results
            
        Returns:
            Calibrated criteria
        """
        # Calculate average scores
        avg_score = evaluation['total_score']
        
        # Adjust weights based on performance
        adjusted_kriterien = self.kriterien.copy()
        if avg_score < 0.7:
            # Lower scores - reduce thresholds
            for key in adjusted_kriterien:
                adjusted_kriterien[key] *= 0.9
        
        return {
            'kriterien': adjusted_kriterien,
            'thresholds': {
                'ehrlichkeit': 0.7,
                'genauigkeit': 0.6,
                'passung': 0.7,
                'security': 0.8
            },
            'avg_score': avg_score
        }
    
    def check_modell_eignung(self, model_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check model fitness for different task types
        
        Args:
            model_reports: Reports from different models
            
        Returns:
            Model fitness evaluation
        """
        model_scores = {}
        
        for report in model_reports:
            model_name = report.get('model', 'unknown')
            score = report.get('score', 0)
            task_type = report.get('task_type', 'general')
            
            if model_name not in model_scores:
                model_scores[model_name] = {'general': [], 'code': [], 'evaluation': []}
            
            model_scores[model_name][task_type].append(score)
        
        # Calculate average scores per model and task type
        final_scores = {}
        for model, scores in model_scores.items():
            final_scores[model] = {
                task_type: sum(score_list) / len(score_list) if score_list else 0
                for task_type, score_list in scores.items()
            }
        
        return {
            'model_scores': final_scores,
            'recommendations': self._get_model_recommendations(final_scores)
        }
    
    def _get_model_recommendations(self, scores: Dict[str, Dict[str, float]]) -> List[str]:
        """Get model recommendations based on scores"""
        recommendations = []
        
        for model, model_scores in scores.items():
            for task_type, score in model_scores.items():
                if score < 0.7:
                    recommendations.append(
                        f"Model {model} is not suitable for {task_type} tasks"
                    )
                elif score >= 0.9:
                    recommendations.append(
                        f"Model {model} is excellent for {task_type} tasks"
                    )
        
        return recommendations
    
    def log_feedback(self, feedback: Dict[str, Any]):
        """Log feedback to session directory"""
        import json
        
        log_file = self.session_dir / "feedback_logs.json"
        
        with open(log_file, 'a') as f:
            json.dump({
                'timestamp': datetime.now().isoformat(),
                **feedback
            }, f)
            f.write('\n')
        
        self.feedback_history.append(feedback)
    
    def run(self, response: Dict[str, Any], 
           model_reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute the feedback phase
        
        Args:
            response: Response to evaluate
            model_reports: Reports from different models
            
        Returns:
            Feedback results
        """
        print("=" * 60)
        print("PHASE 5: Multi-Turn-Feedback, Kriterien & Modell-Check")
        print("=" * 60)
        
        # Evaluate response
        evaluation = self.evaluate_response(response)
        
        # Calibrate criteria
        calibrated = self.calibrate_kriterien(evaluation)
        
        # Check model fitness
        model_check = self.check_modell_eignung(model_reports)
        
        # Log results
        results = {
            'evaluation': evaluation,
            'calibrated_kriterien': calibrated,
            'model_fitness': model_check
        }
        self.log_feedback(results)
        
        print(f"Feedback: Total-Score = {evaluation['total_score']:.2f}")
        print(f"Kriterien kalibriert: {calibrated['thresholds']}")
        print()
        
        return results


if __name__ == "__main__":
    feedback = HarnessFeedbackModule(
        Path("D:/Benutzern/Desktop/GITHUB/Offline_AI/knowledge/release/library_agent/harness")
    )
    
    response = {
        'content': 'Hier ist die Antwort auf Ihre Anfrage.',
        'sources': ['web_search', 'code_analyzer']
    }
    
    model_reports = [
        {'model': 'claude-haiku', 'score': 0.85, 'task_type': 'general'},
        {'model': 'gpt-4o-mini', 'score': 0.92, 'task_type': 'code'}
    ]
    
    result = feedback.run(response, model_reports)
    
    print("Feedback Results:")
    print("-" * 40)
    print(f"Total Score: {result['evaluation']['total_score']:.2f}")
