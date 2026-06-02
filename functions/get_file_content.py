import os
from google.genai import types

def get_file_content(working_directory, file_path):
    full_path = os.path.join(working_directory, file_path)
    abs_working_directory = os.path.abspath(working_directory)
    abs_full_path = os.path.abspath(full_path)
    
    if not (abs_full_path == abs_working_directory or abs_full_path.startswith(abs_working_directory + os.sep)):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.isfile(full_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    
    try:
        with open(full_path, "r") as f:
            file_content_string = f.read()
            if len(file_content_string) > 10000:
                file_content_string = file_content_string[:10000] + f"\n [...File \"{file_path}\" truncated at 10000 characters]"
        return file_content_string
    except Exception as e:
        return f'Error: could not read file "{file_path}": {e}'
    


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieve the content of a specified file within the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to get the content from, relative to the working directory.",
            ),

        },
    ),
)