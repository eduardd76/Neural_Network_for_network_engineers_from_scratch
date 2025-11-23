"""
Sandboxed Python execution environment
"""

import sys
import io
import os
import json
import base64
from typing import Dict, Any, List, Optional, Tuple
from contextlib import redirect_stdout, redirect_stderr
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt


class PythonSandbox:
    """Execute Python code in a restricted environment"""

    def __init__(self, timeout: int = 30):
        self.timeout = timeout
        self.allowed_modules = {
            'numpy', 'np', 'pandas', 'pd', 'matplotlib', 'plt',
            'seaborn', 'sns', 'torch', 'sklearn', 'json', 'math',
            'collections', 'itertools', 'functools'
        }

    def execute(self, code: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute code and capture output

        Returns:
            Dict with keys: success, output, plots, metrics, error
        """
        # Prepare execution context
        exec_globals = self._prepare_globals(context or {})

        # Capture stdout/stderr
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()

        # Clear any existing plots
        plt.clf()
        plt.close('all')

        plots = []
        metrics = {}

        try:
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Execute the code
                exec(code, exec_globals)

                # Capture any matplotlib figures
                plots = self._capture_plots()

                # Extract metrics if they were set
                if '_metrics' in exec_globals:
                    metrics = exec_globals['_metrics']

            output = stdout_capture.getvalue()
            error_output = stderr_capture.getvalue()

            return {
                'success': True,
                'output': output,
                'error_output': error_output,
                'plots': plots,
                'metrics': metrics,
                'variables': self._extract_safe_variables(exec_globals)
            }

        except Exception as e:
            return {
                'success': False,
                'output': stdout_capture.getvalue(),
                'error': str(e),
                'error_type': type(e).__name__,
                'plots': [],
                'metrics': {}
            }

    def _prepare_globals(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare global namespace for execution"""
        import numpy as np
        import pandas as pd
        import matplotlib.pyplot as plt
        import seaborn as sns

        # Try to import torch, but don't fail if not available
        try:
            import torch
            import torch.nn as nn
        except ImportError:
            torch = None
            nn = None

        exec_globals = {
            '__builtins__': self._get_safe_builtins(),
            'np': np,
            'numpy': np,
            'pd': pd,
            'pandas': pd,
            'plt': plt,
            'matplotlib': matplotlib,
            'sns': sns,
            'seaborn': sns,
            'torch': torch,
            'nn': nn,
            'json': json,
            '_metrics': {},  # For storing metrics
        }

        # Add context variables
        exec_globals.update(context)

        return exec_globals

    def _get_safe_builtins(self) -> Dict[str, Any]:
        """Return safe subset of builtins"""
        safe_builtins = {
            'print': print,
            'len': len,
            'range': range,
            'enumerate': enumerate,
            'zip': zip,
            'map': map,
            'filter': filter,
            'sum': sum,
            'min': min,
            'max': max,
            'abs': abs,
            'round': round,
            'sorted': sorted,
            'list': list,
            'dict': dict,
            'set': set,
            'tuple': tuple,
            'str': str,
            'int': int,
            'float': float,
            'bool': bool,
            'isinstance': isinstance,
            'type': type,
            'True': True,
            'False': False,
            'None': None,
        }
        return safe_builtins

    def _capture_plots(self) -> List[str]:
        """Capture matplotlib figures as base64 encoded images"""
        plots = []

        # Get all figure numbers
        figs = plt.get_fignums()

        for fig_num in figs:
            fig = plt.figure(fig_num)

            # Save to bytes buffer
            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)

            # Encode as base64
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plots.append(f"data:image/png;base64,{img_base64}")

            buf.close()

        # Clear figures
        plt.close('all')

        return plots

    def _extract_safe_variables(self, exec_globals: Dict[str, Any]) -> Dict[str, Any]:
        """Extract safe variables from execution context"""
        safe_vars = {}

        for key, value in exec_globals.items():
            if key.startswith('_'):
                continue

            # Only include simple types
            if isinstance(value, (int, float, str, bool, list, dict)):
                try:
                    # Test if JSON serializable
                    json.dumps(value)
                    safe_vars[key] = value
                except:
                    pass

        return safe_vars


class SessionManager:
    """Manage user sessions with persistent state"""

    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Get or create a session"""
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                'context': {},
                'history': [],
                'created_at': None
            }
        return self.sessions[session_id]

    def update_session(self, session_id: str, context: Dict[str, Any]):
        """Update session context"""
        session = self.get_session(session_id)
        session['context'].update(context)

    def clear_session(self, session_id: str):
        """Clear session data"""
        if session_id in self.sessions:
            del self.sessions[session_id]
