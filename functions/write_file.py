import os
from google.genai import types



def write_file(working_directory, file_path, content):
    full_path = os.path.join(working_directory , file_path)
    abs_working_dir = os.path.abspath(working_directory)
    abs_fullpath = os.path.abspath(full_path)

    if not (abs_fullpath.startswith(abs_working_dir) or abs_fullpath == abs_working_dir):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    parent_dir = os.path.dirname(full_path)
    if parent_dir and not os.path.exists(parent_dir):
        try:
            os.makedirs(parent_dir)
        except Exception as e:
            return f'Error: Cannot create parent directory for "{full_path}": {e}'
        
    try:
        with open(full_path, "w") as f:
            f.write(content)
            return f'Successfully wrote to "{full_path}" ({len(content)} characters written)'
    except Exception as e :
        return f'Error: Cannot write to "{full_path}": {e}'
    
schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specified file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to write to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to write into the file.",
            ),
        }, 
    ),
)
