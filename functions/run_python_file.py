import os
# subprocess lets this program start and manage another process.
# Here, we'll use it to run a Python file as if we typed
# "python file.py" in the terminal.
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a specified Python file and returns its output in the working directory of the given file path",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read content from, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of arguments to pass to the Python script",
            )
         },
        required=["file_path"]
    )
)

def run_python_file(working_directory, file_path, args=None):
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
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        # Check that the requested file is a Python file.
        # endswith(".py") returns True if the file path ends with ".py".
        # If it does not end with ".py", we should not try to run it as Python code.
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        if not os.path.isfile(file_path_abs):
            # if the target does not exist or is not a normal file, return an error string instead of reading it.
            return f'Error: "{file_path}" does not exist or is not a regular file'
        


        # Build the command that will be passed to subprocess.run later.
        # The command is a list where the first item is the program to run,
        # and the second item is the file that program should execute.
        # This is similar to running: python /absolute/path/to/file.py
        command = ["python", file_path_abs]
        # If the caller provided extra command-line arguments,
        # add them to the command list.
        # extend() adds each item from args to the end of command.
        # Example:
        # command starts as ["python", "main.py"]
        # args is ["3 + 5"]
        # command becomes ["python", "main.py", "3 + 5"]
        if args:
            command.extend(args)      
        
        # Run the command as a separate process and save the result.
        completed_process = subprocess.run(    
            # Use the command list we built earlier, such as:
            # ["python", "/absolute/path/to/main.py", "3 + 5"]
            command,

            # Run the command from the permitted working directory
            cwd=working_dir_abs,
            
            # Capture stdout and stderr instead of printing them directly.
            capture_output=True,
            
            # Decode output into normal strings instead of bytes
            text=True,

            # Stop the process if it runs longer than 30 seconds
            timeout=30,
            )

        # Create a list to collect the pieces of output we want to return.
        # We'll add messages to this list based on the process results,
        # then join them into one string at the end.

        output_parts = [] 

        # A return code of 0 usually means the program finished successfully.
        # A non-zero return code usually means the program had an error.
        # If that happened, include the exit code in our returned output.

        if completed_process.returncode != 0:
            output_parts.append(f"Process exited with code {completed_process.returncode}")

        # stdout is the normal output from the program.
        # For example, anything printed with print() usually appears here.
        # If stdout has content, add it to our output list with a label.

        if completed_process.stdout:
            output_parts.append(f"STDOUT:\n{completed_process.stdout}")

        # stderr is the error output from the program.
        # Tracebacks and error messages usually appear here.
        # if stderr has content, add it to our output list with a label. 

        if completed_process.stderr:
            output_parts.append(f"STDERR:\n{completed_process.stderr}")

        # if the program did not write anything to stdout or stderr,
        # add a fallback message so the caller still gets a useful result.
        if not completed_process.stdout and not completed_process.stderr:
            output_parts.append("No output produced")
        
        # combine all collected output pieces into one string.
        # "\n".join(...) puts a new line between each piece.
        return "\n".join(output_parts)
    
    except Exception as e:
        return f"Error: executing Python file: {e}"