#Reads the contents of a file, but only if the file is inside the allowed working directory.
#Returns the file contents as a string, or an error string if something goes wrong

import os
from google.genai import types
from config import MAX_CHARS
#MAX_CHARS limits how much of a file we read so very large files do not get loaded all at once.

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the content of a file at the given path.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read content from, relativ to the working directory"
            )
        },
        required=["file_path"]
    )
)

def get_file_content(working_directory, file_path):
    try:
        #Convert paths to absolute paths so we can safely compare where they point
        working_dir_abs = os.path.abspath(working_directory)
        #join the working directory with the requested file path before converting it to an absolute path.
        file_path_abs = os.path.abspath(os.path.join(working_directory, file_path))

        # use file_path_abs rather than file_path to prevent running / reading a wrong file that is located in the same directory from which you are running python

        #commonpath returns the shared path, not a boolean, so compare it to the allowed root directory.
        shared_path = os.path.commonpath([working_dir_abs, file_path_abs])
        #if the shared path is not the working directory, the requested file is outside the allowed area.
        if shared_path != working_dir_abs:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(file_path_abs):
            # if the target does not exist or is not a normal file, return an error string instead of reading it.
            return f'Error: File not found or is not a regular file: "{file_path}"'
            

        with open(file_path_abs, "r") as f:
            content = f.read(MAX_CHARS)
            #Read only up to MAX_CHARS so large files do not overload the program

            # If one more character exists, the file was longer than MAX_CHARS.
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                # Append a truncation notice only when the file has more data after the first MAX_CHARS characters. 
        return content
    except Exception as e:
        return f"Error: {e}"
