"""
Tests for code sandbox execution
"""

import pytest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '../packages'))

from lesson_runtime.sandbox import PythonSandbox


def test_sandbox_initialization():
    """Test sandbox initializes correctly"""
    sandbox = PythonSandbox()
    assert sandbox is not None
    assert sandbox.timeout == 30


def test_simple_execution():
    """Test simple code execution"""
    sandbox = PythonSandbox()

    code = "print('Hello, World!')"
    result = sandbox.execute(code)

    assert result['success'] is True
    assert 'Hello, World!' in result['output']


def test_numpy_execution():
    """Test NumPy code execution"""
    sandbox = PythonSandbox()

    code = """
import numpy as np
arr = np.array([1, 2, 3, 4, 5])
print(f"Array sum: {arr.sum()}")
"""
    result = sandbox.execute(code)

    assert result['success'] is True
    assert 'Array sum: 15' in result['output']


def test_error_handling():
    """Test error handling in sandbox"""
    sandbox = PythonSandbox()

    code = "1 / 0"  # Division by zero
    result = sandbox.execute(code)

    assert result['success'] is False
    assert 'error' in result
    assert 'ZeroDivisionError' in result['error_type']


def test_matplotlib_plot_capture():
    """Test matplotlib plot capture"""
    sandbox = PythonSandbox()

    code = """
import matplotlib.pyplot as plt
import numpy as np

x = np.linspace(0, 10, 100)
y = np.sin(x)

plt.figure()
plt.plot(x, y)
plt.title('Sine Wave')
"""
    result = sandbox.execute(code)

    assert result['success'] is True
    assert len(result['plots']) > 0
    assert result['plots'][0].startswith('data:image/png;base64,')


def test_context_variables():
    """Test execution with context variables"""
    sandbox = PythonSandbox()

    context = {'x': 10, 'y': 20}
    code = """
result = x + y
print(f"Result: {result}")
"""
    result = sandbox.execute(code, context)

    assert result['success'] is True
    assert 'Result: 30' in result['output']


def test_restricted_builtins():
    """Test that dangerous operations are restricted"""
    sandbox = PythonSandbox()

    # Test that file operations are not available
    code = "open('test.txt', 'w')"
    result = sandbox.execute(code)

    # Should fail because 'open' is not in safe builtins
    assert result['success'] is False


def test_variable_extraction():
    """Test extraction of safe variables"""
    sandbox = PythonSandbox()

    code = """
a = 42
b = "hello"
c = [1, 2, 3]
"""
    result = sandbox.execute(code)

    assert result['success'] is True
    assert 'variables' in result
    assert result['variables']['a'] == 42
    assert result['variables']['b'] == "hello"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
