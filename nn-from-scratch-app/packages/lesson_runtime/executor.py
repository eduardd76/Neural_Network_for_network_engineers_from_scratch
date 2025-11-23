"""
Code Executor - Manages code execution with caching and error handling
"""

import hashlib
import json
from typing import Dict, Any, Optional
from .sandbox import PythonSandbox, SessionManager


class ExecutionCache:
    """Cache execution results for performance"""

    def __init__(self, max_size: int = 1000):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size

    def _get_cache_key(self, code: str, context: Dict[str, Any]) -> str:
        """Generate cache key from code and context"""
        content = code + json.dumps(context, sort_keys=True)
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, code: str, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get cached result"""
        key = self._get_cache_key(code, context)
        return self.cache.get(key)

    def set(self, code: str, context: Dict[str, Any], result: Dict[str, Any]):
        """Cache result"""
        if len(self.cache) >= self.max_size:
            # Simple LRU: remove oldest
            self.cache.pop(next(iter(self.cache)))

        key = self._get_cache_key(code, context)
        self.cache[key] = result


class CodeExecutor:
    """High-level code execution interface"""

    def __init__(self):
        self.sandbox = PythonSandbox(timeout=30)
        self.cache = ExecutionCache()
        self.session_manager = SessionManager()

    async def execute(
        self,
        code: str,
        lesson_id: str,
        cell_id: str,
        context: Optional[Dict[str, Any]] = None,
        session_id: Optional[str] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        Execute code with session management

        Args:
            code: Python code to execute
            lesson_id: Lesson identifier
            cell_id: Cell identifier
            context: Additional context variables
            session_id: User session ID
            use_cache: Whether to use cached results

        Returns:
            Execution result dictionary
        """
        context = context or {}

        # Get session context if session_id provided
        if session_id:
            session = self.session_manager.get_session(session_id)
            # Merge session context with provided context
            full_context = {**session['context'], **context}
        else:
            full_context = context

        # Check cache
        if use_cache:
            cached = self.cache.get(code, full_context)
            if cached:
                return {**cached, 'from_cache': True}

        # Execute code
        result = self.sandbox.execute(code, full_context)

        # Update session context with new variables
        if session_id and result['success']:
            self.session_manager.update_session(
                session_id,
                result.get('variables', {})
            )

        # Cache successful results
        if result['success'] and use_cache:
            self.cache.set(code, full_context, result)

        # Add metadata
        result['lesson_id'] = lesson_id
        result['cell_id'] = cell_id
        result['from_cache'] = False

        return result

    def clear_session(self, session_id: str):
        """Clear user session"""
        self.session_manager.clear_session(session_id)

    def get_session_context(self, session_id: str) -> Dict[str, Any]:
        """Get current session context"""
        session = self.session_manager.get_session(session_id)
        return session['context']
