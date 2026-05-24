import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try: # Notice that directory has a default value of "." — meaning if no directory is passed, it defaults to the working directory itself.
        working_dir_abs_path = os.path.abspath(working_directory)

        target_dir = os.path.normpath(os.path.join(working_dir_abs_path, directory))

        # Write a boolean variable (the lesson suggests valid_target_dir) that is True when the target is safely inside the working directory.
        valid_target_dir = os.path.commonpath([working_dir_abs_path, target_dir]) == working_dir_abs_path
        
        # Add an if statement that checks whether valid_target_dir is not true, and returns that error string.
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        # After your valid_target_dir check, add another check: if target_dir is not a directory, return this error string:
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        
        # create an empty list
        lines = []

        # Loop over every item name in the target directory
        for name in os.listdir(target_dir):
            
            #build the full path to hits item by joining target_dir with the name
            full_path = os.path.join(target_dir, name)
            
            #get the size of this item in bytes
            size = os.path.getsize(full_path)
            
            #check whether this item is itself a directory
            is_dir = os.path.isdir(full_path)

            #format this item as a string 
            line = f"- {name}: file_size={size} bytes, is_dir={is_dir}"
            #and add it to our list
            lines.append(line)

            # After the loop: join all lines with newlines and return the result
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"