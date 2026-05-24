import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    # Load environment variables from your .env file.
    # This lets os.environ access GEMINI_API_KEY.
    load_dotenv()
    # Read the API key from the environment.
    # If this is missing, the Gemini client cannot authenticate.
    api_key = os.environ.get("GEMINI_API_KEY")
    # Fail early if the API key is missing.
    # This is better than getting a confusing API error later.
    if api_key is None:
        raise RuntimeError ("API KEY is not given")
    # Create the Gemini client once.
    # This client is reused for every model call in the agent loop.
    client = genai.Client(api_key=api_key)
    # Create the command-line parser.
    # This lets the user pass a prompt and optional flags.
    parser = argparse.ArgumentParser(description="Chatbot")
    # Positional argument: the user's request.
    # Example: uv run main.py "explain the calculator"
    parser.add_argument("user_prompt", type=str, help="User prompt")
    # Optional flag: if provided, print extra debugging/token info.
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    # Parse the actual command-line arguments.
    args = parser.parse_args()

    # Start the conversation history with the user's first message.
    # The model will receive this list every time generate_content is called.
    messages = [
        types.Content(
            role="user", 
            parts=[types.Part(text=args.user_prompt)],
        )
    ]
    # Agent loop:
    # Run at most N times so the program cannot spin forever.
    for _ in range(20):
        # Ask the model what to do next using the FULL conversation history.
        response = client.models.generate_content(
            model='gemini-2.5-flash', 
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
        )
        # Make sure token usage metadata exists before reading it.
        if not response.usage_metadata:
            raise RuntimeError("there is not usage of metadata")  
        
        if args.verbose:
            # Print the original user prompt.
            print (f"User prompt: {args.user_prompt}")
            # Print prompt token count from this model call.
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            # Print response token count from this model call. 
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        # Important memory step:
        # Add the model's response content to the conversation history.
        # This includes tool-call requests the model made.
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)


        # If there are no tool calls, the model is done.
        # Print the final answer and stop the program.
        if not response.function_calls:
            print(response.text)
            return
        
        # If there ARE tool calls, collect their results here.
        function_responses = []
            
        # Loop through each function call requested by the model.  
        for item in response.function_calls:
            
            # Actually execute the requested function.
            function_call_result = call_function(item, args.verbose)
                
            # Validate that the tool result has parts.
            if not function_call_result.parts:
                raise RuntimeError("there is no data")
            
            # Validate that the tool result contains a function response.
            if function_call_result.parts[0].function_response is None:
                raise RuntimeError("there is no entry")
                
            # Validate that the function response has actual response data.
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("function call returned no response")
                
            # Add the tool response part to the list we'll send back to the model.
            function_responses.append(function_call_result.parts[0])
                
            # In verbose mode, print the raw function response for debugging.
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
        # Second memory step:
        # Send all tool results back into the conversation as a user-role message.
        # This lets the next loop iteration's model call see what the tools returned.
        messages.append(
            types.Content(
                role="user",
                parts = function_responses,
            )
        )
    print("Agent failed to complete within the maximum number of iterations")
if __name__ == "__main__":
    main()