"""
Harness² Core Module - Start & Naming
Version: 1.0
Created: 04.12.2026

This module handles the initial setup phase:
- Notebook name detection
- Backup file creation (<NOTEBOOK_NAME>_01.bak)
- Session initialization
- SQLite and log folder setup
"""

import os
import shutil
from datetime import datetime
from pathlib import Path
import sqlite3


class HarnessStartModule:
    """Module 1: Start & Naming with backup protection"""
    
    def __init__(self, notebook_path: str):
        """
        Initialize the start module with notebook path
        
        Args:
            notebook_path: Path to the active .ipynb file
        """
        self.notebook_path = Path(notebook_path)
        self.backup_path = self._create_backup_path()
        self.session_dir = self.notebook_path.parent / f".harness_session_{self.notebook_path.stem}"
        
    def _create_backup_path(self) -> Path:
        """Create backup path: <NOTEBOOK_NAME>_01.bak"""
        stem = self.notebook_path.stem
        return self.notebook_path.parent / f"{stem}_01.bak"
    
    def create_backup(self) -> Path:
        """
        Create 1:1 copy of notebook as backup
        Backup is NEVER overwritten or deleted (Schutzregel)
        
        Returns:
            Path to the backup file
        """
        if self.backup_path.exists():
            print(f"⚠️  Backup already exists: {self.backup_path}")
            print("   (Schutzregel: Backup wird niemals überschrieben)")
            return self.backup_path
        
        shutil.copy2(self.notebook_path, self.backup_path)
        print(f"✓ Backup created: {self.backup_path}")
        return self.backup_path
    
    def initialize_session(self) -> Path:
        """
        Initialize session directory with log folder and SQLite database
        
        Returns:
            Path to session directory
        """
        # Create session directory
        self.session_dir.mkdir(parents=True, exist_ok=True)
        
        # Create log folder
        log_dir = self.session_dir / "logs"
        log_dir.mkdir(exist_ok=True)
        
        # Initialize SQLite database
        db_path = self.session_dir / "session_data.db"
        self._init_sqlite_db(db_path)
        
        print(f"✓ Session initialized: {self.session_dir}")
        return self.session_dir
    
    def _init_sqlite_db(self, db_path: Path):
        """Initialize SQLite database with required schema"""
        if db_path.exists():
            return  # Database already exists
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                notebook_name TEXT NOT NULL,
                backup_file TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'active'
            )
        ''')
        
        # Insert initial session record
        cursor.execute('''
            INSERT INTO sessions (notebook_name, backup_file, status)
            VALUES (?, ?, 'active')
        ''', (str(self.notebook_path), str(self.backup_path)))
        
        conn.commit()
        conn.close()
        print(f"✓ SQLite database initialized: {db_path}")
    
    def run(self) -> dict:
        """
        Execute the complete start phase
        
        Returns:
            Dictionary with session information
        """
        print("=" * 60)
        print("PHASE 1: Start & Naming")
        print("=" * 60)
        
        # Step 1: Create backup
        backup_path = self.create_backup()
        
        # Step 2: Initialize session
        session_dir = self.initialize_session()
        
        # Step 3: Gather session info
        session_info = {
            "notebook_path": str(self.notebook_path),
            "backup_path": str(backup_path),
            "session_dir": str(session_dir),
            "timestamp": datetime.now().isoformat(),
            "status": "ready"
        }
        
        print(f"✓ Phase 1 complete - Ready for notebook execution")
        print()
        
        return session_info


# Example usage
if __name__ == "__main__":
    # Test with a sample notebook
    notebook_path = r"D:\Benutzern\Desktop\GITHUB\Offline_AI\test_notebook.ipynb"
    
    # Create test notebook if it doesn't exist
    test_dir = Path(notebook_path).parent
    test_dir.mkdir(parents=True, exist_ok=True)
    if not Path(notebook_path).exists():
        with open(notebook_path, "w") as f:
            f.write('{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":4}')
    
    harness = HarnessStartModule(notebook_path)
    result = harness.run()
    
    print("Session Info:")
    print("-" * 40)
    for key, value in result.items():
        print(f"{key}: {value}")
