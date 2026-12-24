"""
Harness² Core Module - Monitor & Logging (Augen/Arme)
Version: 1.0
Created: 04.12.2026

This module handles the monitoring and logging phase:
- Observation points (Augen)
- Memory/write channels (Arme)
- Log protocol creation
- SQLite database updates
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
import sqlite3


class HarnessMonitorModule:
    """Module 2: Augen, Arme & Schritt-für-Schritt-Logs"""
    
    def __init__(self, session_dir: Path):
        """
        Initialize the monitor module
        
        Args:
            session_dir: Path to the session directory
        """
        self.session_dir = session_dir
        self.log_dir = session_dir / "logs"
        self.db_path = session_dir / "session_data.db"
        self.observation_points = []
        self.memory_channels = []
        self.blocked_data = []
        
    def register_observation_point(self, name: str, description: str = ""):
        """
        Register an observation point (Augen)
        
        Args:
            name: Unique name for the observation point
            description: What this point observes
        """
        point = {
            "name": name,
            "description": description,
            "recorded_at": None,
            "data": None
        }
        self.observation_points.append(point)
        print(f"✓ Observation point registered: {name}")
    
    def register_memory_channel(self, name: str, channel_type: str = "read_write"):
        """
        Register a memory/write channel (Arm)
        
        Args:
            name: Unique name for the channel
            channel_type: "read", "write", or "read_write"
        """
        channel = {
            "name": name,
            "type": channel_type,
            "records": []
        }
        self.memory_channels.append(channel)
        print(f"✓ Memory channel registered: {name} ({channel_type})")
    
    def create_checkpoint(self, phase: str, status: str = "success", 
                         details: str = "",blocked_data: List[str] = None):
        """
        Create a checkpoint with observation and log records
        
        Args:
            phase: Current phase name
            status: success, warning, error, blocked
            details: Additional information
            blocked_data: List of blocked/unauthorized data items
        """
        timestamp = datetime.now().isoformat()
        checkpoint = {
            "timestamp": timestamp,
            "phase": phase,
            "status": status,
            "details": details,
            "observation_count": len(self.observation_points),
            "memory_channel_count": len(self.memory_channels)
        }
        
        # Record observations
        for point in self.observation_points:
            point["recorded_at"] = timestamp
            point["data"] = f"Checkpoint: {phase}"
        
        # Log to file
        self._log_to_file(checkpoint)
        
        # Update SQLite
        self._log_to_sqlite(checkpoint)
        
        # Handle blocked data
        if blocked_data:
            self.blocked_data.extend(blocked_data)
            self._log_blocked_data(blocked_data)
        
        print(f"✓ Checkpoint created: {phase} - {status}")
    
    def _log_to_file(self, checkpoint: Dict[str, Any]):
        """Log checkpoint to log file"""
        log_file = self.log_dir / f"log_{datetime.now().strftime('%Y%m%d')}.json"
        
        with open(log_file, "a") as f:
            json.dump(checkpoint, f)
            f.write("\n")
    
    def _log_to_sqlite(self, checkpoint: Dict[str, Any]):
        """Log checkpoint to SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO logs (session_id, timestamp, phase, task_type, task_name, status, details)
            VALUES ((SELECT id FROM sessions WHERE status='active'), ?, ?, ?, ?, ?, ?)
        ''', (
            checkpoint["timestamp"],
            checkpoint["phase"],
            "block",  # task_type
            checkpoint.get("details", "")[:100],  # task_name
            checkpoint["status"],
            checkpoint.get("details", "")
        ))
        
        conn.commit()
        conn.close()
    
    def _log_blocked_data(self, blocked_data: List[str]):
        """Log blocked/unauthorized data access attempts"""
        for data_item in blocked_data:
            blocked_entry = {
                "timestamp": datetime.now().isoformat(),
                "blocked_data": data_item[:50] + "..." if len(data_item) > 50 else data_item
            }
            
            # Log to blocked_data file
            blocked_file = self.log_dir / "blocked_data.log"
            with open(blocked_file, "a") as f:
                f.write(json.dumps(blocked_entry) + "\n")
    
    def scan_for_blocked_data(self, text: str) -> List[str]:
        """
        Check text for unauthorized data patterns
        
        Args:
            text: Text to scan
            
        Returns:
            List of blocked/unauthorized data found
        """
        blocked_patterns = [
            # Persönliche Daten
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",  # Email
            r"\b\d{2}\.\d{2}\.\d{4}\b",  # Datumsformat
            r"\b\d{10,}\b",  # Telefonnummern (lang)
            r"\b\d{3}[-]?\d{3}[-]?\d{4}\b",  # US Telefon
            # Finanzdaten
            r"\b\d{4}[-]?\d{4}[-]?\d{4}[-]?\d{4}\b",  # Kreditkarte
            # API Keys
            r"sk-[a-zA-Z0-9]{20,}",  # OpenAI key pattern
            r"api[_-]?key[_-]?\s*[=:]\s*[^\s]+",  # API key pattern
            r"Bearer\s+[a-zA-Z0-9_-]+",  # Bearer token
            # Passwörter
            r"(?i)password\s*[=:]\s*[^\s]+",
            r"(?i)secret\s*[=:]\s*[^\s]+",
        ]
        
        import re
        found_blocked = []
        for pattern in blocked_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            found_blocked.extend(matches)
        
        return list(set(found_blocked))  # Remove duplicates
    
    def run(self) -> Dict[str, Any]:
        """
        Execute the monitoring phase
        
        Returns:
            Dictionary with monitoring summary
        """
        print("=" * 60)
        print("PHASE 2: Augen, Arme & Schritt-für-Schritt-Logs")
        print("=" * 60)
        
        # Register default observation points
        self.register_observation_point("data_input", "Input data reception")
        self.register_observation_point("data_output", "Output generation")
        self.register_observation_point("error_capture", "Error detection")
        self.register_observation_point("fallback_trigger", "Fallback activation")
        self.register_observation_point("skip_trigger", "Skip condition")
        
        # Register memory channels
        self.register_memory_channel("read_memory", "read")
        self.register_memory_channel("write_memory", "write")
        
        # Create initial checkpoint
        self.create_checkpoint(
            phase="monitor_initialized",
            status="success",
            details="Monitor module ready for notebook execution"
        )
        
        summary = {
            "observation_points": len(self.observation_points),
            "memory_channels": len(self.memory_channels),
            "blocked_data_count": len(self.blocked_data),
            "session_dir": str(self.session_dir)
        }
        
        print(f"✓ Phase 2 complete - Monitoring active")
        print()
        
        return summary


# Example usage
if __name__ == "__main__":
    from harness_start import HarnessStartModule
    
    # Initialize session
    notebook_path = r"D:\Benutzern\Desktop\GITHUB\Offline_AI\test_notebook.ipynb"
    harness_start = HarnessStartModule(notebook_path)
    session_info = harness_start.run()
    session_dir = Path(session_info["session_dir"])
    
    # Initialize monitor
    monitor = HarnessMonitorModule(session_dir)
    result = monitor.run()
    
    # Test blocked data detection
    test_text = "Email: test@example.com, Phone: 1234567890, API Key: sk-abc123def456"
    blocked = monitor.scan_for_blocked_data(test_text)
    print(f"Blocked data detected: {blocked}")
