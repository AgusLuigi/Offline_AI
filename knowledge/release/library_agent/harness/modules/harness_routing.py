"""
Harness² Core Module - Decision Tree & Routing
Version: 1.0
Created: 04.12.2026

This module handles the routing phase:
- Decision Tree evaluation
- Source type routing (HTML, Python, Legal, Text, History, Image)
- Minimum source validation
- Quality checks and fallback handling
"""

from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import yaml
import re


@dataclass
class RoutingResult:
    """Result of a routing decision"""
    target_type: str
    tools: List[str]
    sources: List[str]
    depth: int
    confidence: float
    selected_sources: List[str] = field(default_factory=list)


class DecisionTreeRouter:
    """Module 3: Decision Tree & Quellen-Routing"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the router with optional config file
        
        Args:
            config_path: Path to YAML config file with routing rules
        """
        self.config = self._load_config(config_path)
        self.observation_points = []
        
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load routing configuration from YAML file"""
        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        
        # Default config if no file provided
        return {
            'routing': {
                'types': {
                    'html': {
                        'description': 'Web-based research required',
                        'tools': ['web_search', 'web_fetch'],
                        'sources': ['html_pages', 'web_content'],
                        'depth': 2
                    },
                    'python': {
                        'description': 'Code generation or analysis',
                        'tools': ['code_generator', 'code_analyzer', 'python_exec'],
                        'sources': ['python_files', 'code_snippets'],
                        'depth': 3
                    },
                    'legal': {
                        'description': 'Legal inquiry - different search criteria',
                        'tools': ['legal_search', 'statute_lookup'],
                        'sources': ['legal_database', 'regulations'],
                        'depth': 3
                    },
                    'text': {
                        'description': 'Text analysis and interpretation',
                        'tools': ['text_analyzer', 'nlp_processor'],
                        'sources': ['text_documents', 'articles'],
                        'depth': 2
                    },
                    'history': {
                        'description': 'Historical research',
                        'tools': ['history_search', 'archive_lookup'],
                        'sources': ['historical_records', 'archives'],
                        'depth': 3
                    },
                    'image': {
                        'description': 'Image analysis or generation',
                        'tools': ['image_analyzer', 'image_generator'],
                        'sources': ['image_files', 'visual_data'],
                        'depth': 2
                    }
                },
                'minimale_quellen': {
                    'default': 3,
                    'research_intensive': 5
                },
                'protection': [
                    'Eindeutiger Fallback bei unklarem Intent',
                    'Doppelte/_unzuverlässige Quellen filtern',
                    'Widersprüche sichtbar machen',
                    'Maximale Suchtiefe begrenzen'
                ]
            }
        }
    
    def detect_type(self, user_request: str) -> Dict[str, Any]:
        """
        Detect the request type from user input
        
        Args:
            user_request: The user's input text
            
        Returns:
            Dictionary with detected type and confidence
        """
        request_lower = user_request.lower()
        
        # Pattern matching for type detection
        patterns = {
            'html': [
                r'web.*suche', r'internet.*recherche', r'website.*suchen',
                r'online.*information', r'html.*analyze'
            ],
            'python': [
                r'code.*generier', r'python.* Programm', r'code.*schreib',
                r'python.*script', r'funktion.*implementier'
            ],
            'legal': [
                r'gesetz.*frage', r'recht.*anfrage', r'gesetzbuch',
                r' Paragraph.*les', r'gesetzliche.*vorgab'
            ],
            'text': [
                r'text.*analys', r'interpretier.*text', r'schreiber .* text',
                r'lektüre.*text'
            ],
            'history': [
                r'geschichte.*frage', r'historisch.*ereignis', r'vergangenhe(it|t)',
                r'historie.*suche'
            ],
            'image': [
                r'bild.*analys', r'bild.*erstell', r'grafik.*generier',
                r'visuell.*darstel'
            ]
        }
        
        scores = {}
        for type_name, type_patterns in patterns.items():
            for pattern in type_patterns:
                matches = re.findall(pattern, request_lower)
                scores[type_name] = scores.get(type_name, 0) + len(matches)
        
        # Determine best match
        if scores:
            best_type = max(scores, key=scores.get)
            confidence = scores[best_type] / max(sum(scores.values()), 1)
        else:
            best_type = 'text'  # Fallback
            confidence = 0.0
        
        return {
            'detected_type': best_type,
            'confidence': confidence,
            'type_scores': scores
        }
    
    def route(self, user_request: str) -> RoutingResult:
        """
        Route the request to appropriate tools and sources
        
        Args:
            user_request: The user's input text
            
        Returns:
            RoutingResult with target type, tools, sources, and depth
        """
        # Step 1: Detect type
        detection = self.detect_type(user_request)
        target_type = detection['detected_type']
        
        # Step 2: Get routing config for this type
        type_config = self.config['routing']['types'].get(target_type)
        
        if not type_config:
            target_type = 'text'  # Fallback
            type_config = self.config['routing']['types']['text']
        
        # Step 3: Get sources
        sources = type_config.get('sources', [])
        depth = type_config.get('depth', 2)
        
        # Apply minimum source validation
        min_sources = self.config['routing']['minimale_quellen']['default']
        selected_sources = sources[:max(len(sources), min_sources)]
        
        # Step 4: Build result
        result = RoutingResult(
            target_type=target_type,
            tools=type_config.get('tools', []),
            sources=selected_sources,
            depth=depth,
            confidence=detection['confidence']
        )
        
        print(f"✓ Decision Tree: {target_type} (confidence: {detection['confidence']:.2f})")
        print(f"  Tools: {result.tools}")
        print(f"  Sources: {result.sources}")
        print(f"  Depth: {result.depth}")
        
        return result
    
    def validate_sources(self, sources: List[str]) -> Dict[str, Any]:
        """
        Validate sources for quality and consistency
        
        Args:
            sources: List of source names
            
        Returns:
            Validation results with blocked sources
        """
        blocked_patterns = [
            r'blocked', r'unsafe', r'untrusted', r'compromised'
        ]
        
        blocked_sources = []
        for source in sources:
            for pattern in blocked_patterns:
                if re.search(pattern, source.lower()):
                    blocked_sources.append(source)
                    break
        
        return {
            'valid_sources': [s for s in sources if s not in blocked_sources],
            'blocked_sources': blocked_sources
        }
    
    def check_widespruch(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check for contradictions in results
        
        Args:
            results: List of result dictionaries to compare
            
        Returns:
            Contradiction report
        """
        contradictions = []
        
        for i, result1 in enumerate(results):
            for result2 in results[i+1:]:
                if result1.get('source') != result2.get('source'):
                    # Different sources - check for contradictions
                    key1 = result1.get('key_facts', [])
                    key2 = result2.get('key_facts', [])
                    
                    for fact in key1:
                        if fact in key2 and result1.get('interpretation') != result2.get('interpretation'):
                            contradictions.append({
                                'fact': fact,
                                'sources': [result1['source'], result2['source']],
                                'disagreement': True
                            })
        
        return {
            'contradiction_count': len(contradictions),
            'contradictions': contradictions
        }


# Example usage
if __name__ == "__main__":
    router = DecisionTreeRouter()
    
    # Test different request types
    test_requests = [
        "Ich brauche Informationen über Python-Programmierung",
        "Wo kann ich HTML-Webseiten analysieren?",
        "Welche gesetzlichen Vorgaben gelten für XYZ?",
        "Kannst du ein Bild von einem Haus generieren?"
    ]
    
    for request in test_requests:
        print("=" * 60)
        print(f"ANFRAGE: {request}")
        print("-" * 60)
        result = router.route(request)
        print()
