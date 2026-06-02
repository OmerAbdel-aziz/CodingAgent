import os
import subprocess
import sys
from google.genai import types



def run_python_file(working_directory, file_path, args=[]):
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    abs_working_dir = os.path.abspath(working_directory)
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    if not os.path.isfile(abs_file_path):
        return f'Error: "{file_path}" is not a file.'
    if not abs_file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'
    try:
        completed_process = subprocess.run([sys.executable, abs_file_path] + args, check=True, text=True, capture_output=True , timeout=30)
        return f'STDOUT: {completed_process.stdout}\nSTDERR: {completed_process.stderr}\nProcess exited with code: {completed_process.returncode}'
    except subprocess.TimeoutExpired:
        return f'Error: Execution of "{file_path}" timed out after 30 seconds.'
    except subprocess.CalledProcessError as e:
        return f'Error: Execution of "{file_path}" failed with exit code {e.returncode}.\nOutput: {e.output}'
    except Exception as e:
        return f'Error: Execution of "{file_path}" failed with exception: {e}'



schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file within the working directory and returns its output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
        },
    ),
)