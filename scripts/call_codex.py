#!/usr/bin/env python3
"""
Script to call OpenAI's Codex CLI for code comparison and review.
"""

import os
import sys
import json
import subprocess
import shutil

# Maximum length for context fields to prevent CLI overflow
MAX_CONTEXT_LENGTH = 10000

def truncate_if_needed(text, max_length=MAX_CONTEXT_LENGTH):
    """Truncate text if it exceeds max_length, adding truncation notice."""
    if len(text) <= max_length:
        return text
    truncated = text[:max_length]
    return f"{truncated}\n\n[... truncated {len(text) - max_length} characters ...]"

def check_cli_available():
    """Check if Codex CLI is available in PATH."""
    if not shutil.which('codex'):
        return False, "Codex CLI not found in PATH. Please install Codex and ensure it's available."
    return True, None

def call_codex(task_description, claude_solution, file_context="", additional_context="", timeout=60):
    """
    Call Codex CLI to get Codex's solution or review.

    Args:
        task_description: The original task/request
        claude_solution: The code solution from Claude
        file_context: Information about files modified
        additional_context: Any other relevant context
        timeout: Timeout in seconds (default: 60)

    Returns:
        dict with 'response' key or 'error' key
    """

    # Check if CLI is available
    available, error_msg = check_cli_available()
    if not available:
        return {'error': error_msg}

    # Truncate large contexts to prevent CLI overflow
    task_description = truncate_if_needed(task_description, 2000)
    claude_solution = truncate_if_needed(claude_solution, 5000)
    file_context = truncate_if_needed(file_context, 1000)
    additional_context = truncate_if_needed(additional_context, 2000)

    # Construct the prompt for Codex
    prompt = f"""You are an expert code reviewer and software engineer.

ORIGINAL TASK:
{task_description}

CLAUDE'S SOLUTION:
{claude_solution}

{f"FILE CONTEXT:\n{file_context}\n" if file_context else ""}
{f"ADDITIONAL CONTEXT:\n{additional_context}\n" if additional_context else ""}

Please provide:
1. Your alternative solution or approach to this task
2. Code review of Claude's solution (strengths, weaknesses, potential issues)
3. Key differences between your approach and Claude's
4. Recommendations for the best approach

Format your response clearly with sections."""

    try:
        # Try to call Codex CLI using 'exec' command for non-interactive usage
        result = subprocess.run(
            ['codex', 'exec', '--skip-git-repo-check', prompt],
            text=True,
            capture_output=True,
            timeout=timeout
        )

        if result.returncode != 0:
            # Include both stderr and any stdout for better debugging
            error_msg = result.stderr
            if result.stdout:
                error_msg += f"\nPartial output: {result.stdout[:500]}"
            return {
                'error': f'Codex CLI error (exit code {result.returncode}): {error_msg}'
            }

        return {
            'response': result.stdout,
            'model': 'codex-cli'
        }

    except FileNotFoundError:
        return {
            'error': 'Codex CLI not found. Please ensure Codex is installed and available in your PATH.'
        }
    except subprocess.TimeoutExpired:
        return {
            'error': f'Codex CLI timed out after {timeout} seconds. Try increasing the timeout or reducing input size.'
        }
    except Exception as e:
        return {
            'error': f'Unexpected error calling Codex CLI: {str(e)}'
        }

def main():
    """
    Main function for CLI usage.
    Expects JSON input with task_description, claude_solution, and optional context.
    """
    if len(sys.argv) < 2:
        print(json.dumps({
            'error': 'Usage: call_codex.py <json_input_file>',
            'example': {
                'task_description': 'Create a function to...',
                'claude_solution': 'def my_function()...',
                'file_context': 'Optional file context',
                'additional_context': 'Optional additional context',
                'timeout': 60
            }
        }))
        sys.exit(1)

    # Read input
    try:
        if sys.argv[1] == '-':
            input_data = json.load(sys.stdin)
        else:
            with open(sys.argv[1], 'r') as f:
                input_data = json.load(f)
    except json.JSONDecodeError as e:
        print(json.dumps({
            'error': f'Invalid JSON input: {str(e)}'
        }))
        sys.exit(1)
    except FileNotFoundError:
        print(json.dumps({
            'error': f'Input file not found: {sys.argv[1]}'
        }))
        sys.exit(1)

    result = call_codex(
        task_description=input_data.get('task_description', ''),
        claude_solution=input_data.get('claude_solution', ''),
        file_context=input_data.get('file_context', ''),
        additional_context=input_data.get('additional_context', ''),
        timeout=input_data.get('timeout', 60)
    )

    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
