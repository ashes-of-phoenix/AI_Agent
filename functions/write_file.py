import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes new content for a file in the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to add content to, relative to the working directory"
            ),
            "content":types.Schema(
                type=types.Type.STRING,
                description="A text string to be added as new content inside the specified file, within the working directory"
            )
        },
        required=["file_path", "content"]
    )
)

def write_file(working_directory, file_path, content):
    try:
        #Convert paths to absolute paths so we can safely compare where they point
        working_dir_abs = os.path.abspath(working_directory)
        #join the working directory with the requested file path before converting it to an absolute path.
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))
        #commonpath returns the shared path, not a boolean, so compare it to the allowed root directory.
        shared_path = os.path.commonpath([working_dir_abs, file_path_abs])
        #if the shared path is not the working directory, the requested file is outside the allowed area.
        if shared_path != working_dir_abs:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if os.path.isdir(file_path_abs):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        # os.makedirs creates the full directory chain; exist_ok=True prevents errors if it already exists
        os.makedirs(os.path.dirname(file_path_abs), exist_ok=True)
        # Ensure all parent directories exist before writing; safe to call even if they already exist
        # Like "mkdir -p" in bash: creates missing folders in the chain, silently skips existing ones

        with open(file_path_abs, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: Cannot write to "{file_path}" as it is a directory'