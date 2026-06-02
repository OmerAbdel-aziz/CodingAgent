import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    full_path = os.path.join(working_directory, directory)
    abs_working_directory = os.path.abspath(working_directory)
    abs_full_path = os.path.abspath(full_path)
    
    
    if not (abs_full_path == abs_working_directory or abs_full_path.startswith(abs_working_directory + os.sep)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    
    if not os.path.isdir(full_path):
        return f'Error: "{directory}" is not a directory'
    
    items = os.listdir(full_path)
    result_str = f'Result for current directory: \n'
    for item in items:
        try:
            size = os.path.getsize(os.path.join(full_path, item))
            isdir = os.path.isdir(os.path.join(full_path, item))
            result_str += f'    - {item}, file_size={size} bytes, is_dir={isdir} \n'
        except Exception as e:
            result_str += f'Error: can not access item "{item}": {e}\n'

    return result_str


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


