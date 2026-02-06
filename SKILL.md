---
name: codex-compare
description: Bidirectional AI code comparison - compare solutions between Claude and OpenAI Codex/o3-mini, or get code reviews from either AI. Works both ways - Claude can call Codex, or Codex can call Claude. Use when the user explicitly requests to compare solutions with the other AI, have it review code, get an alternative approach, or asks for a second opinion. Triggers include "compare with Codex/Claude", "ask Codex/Claude to review this", "what would Codex/Claude do", or "get the other AI's opinion on this code".
---

# AI Code Comparison and Review (Bidirectional)

This skill enables bidirectional code comparison and review between Claude and OpenAI's models (o3-mini/Codex). Either AI can call the other for reviews and alternative solutions, presenting both approaches side-by-side for comparison.

## When to Use

Use this skill when the user explicitly requests:
- Comparing solutions between the two AIs
- Having the other AI review generated code
- Getting an alternative solution from the other AI
- A second opinion on code implementation

## Bidirectional Usage

This skill works in both directions:

**When Claude calls Codex:**
- Use `scripts/call_codex.py`
- Calls the `codex` CLI command
- No API keys required (uses installed Codex CLI)

**When Codex calls Claude:**
- Use `scripts/call_claude.py`
- Calls the `claude code` CLI command
- No API keys required (uses installed Claude Code CLI)

The workflow is identical in both directions - just swap which AI is the "generator" and which is the "reviewer".

## Workflow

### 1. Gather Context

Before calling Codex, collect:

- **Original task**: The user's request that led to the code generation
- **Claude's solution**: The complete code you generated (or relevant portions if very long)
- **File context**: Which files were created/modified and their purpose
- **Key decisions**: Important architectural or implementation choices you made
- **Constraints**: Language, framework, performance requirements, coding standards

### 2. Prepare Input for Codex

Create a JSON file with the gathered context:

```json
{
  "task_description": "Original user request verbatim",
  "claude_solution": "Your complete code solution",
  "file_context": "Files modified: file1.py (authentication logic), file2.py (API endpoints)",
  "additional_context": "Using FastAPI, Python 3.10+, must handle rate limiting",
  "timeout": 60
}
```

**Field limits (automatic truncation):**
- `task_description`: 2000 chars (truncated with notice if exceeded)
- `claude_solution`: 5000 chars
- `file_context`: 1000 chars
- `additional_context`: 2000 chars
- `timeout`: Custom timeout in seconds (optional, default: 60)

Save this to a temporary file in the scratchpad directory.

### 3. Call the Other AI

**If Claude is calling Codex:**

```bash
python3 scripts/call_codex.py <path-to-input-json>
```

**Prerequisites:**
- Codex CLI installed and available in PATH
- No API keys or Python packages required

**If Codex is calling Claude:**

```bash
python3 scripts/call_claude.py <path-to-input-json>
```

**Prerequisites:**
- Claude Code CLI installed and available in PATH
- No API keys or Python packages required

### 4. Present Comparison

Format the results as a clear side-by-side comparison:

```markdown
## Code Comparison: [Task Description]

### Context
[Brief summary of the task and requirements]

### Claude's Approach
**Key decisions:**
- [Decision 1]
- [Decision 2]

**Code:**
[Your code with explanations]

### Codex's Approach
[Codex's response including their solution and analysis]

### Analysis
**Similarities:**
- [What both approaches have in common]

**Key Differences:**
- [Difference 1: Your approach vs Codex's approach]
- [Difference 2: Trade-offs between approaches]

**Code Review Points:**
[Any issues or improvements Codex identified]

### Recommendation
[Synthesis of the best ideas from both approaches, or recommendation on which to use]
```

### 5. Offer Next Steps

After presenting the comparison, offer to:
- Implement suggestions from Codex's review
- Merge the best ideas from both approaches
- Explain any differences in more detail
- Try a different approach based on the comparison

## Best Practices

### Context Quality

- Include the complete original user request, not a paraphrased version
- Show the full code solution when possible (truncate only if extremely long)
- Mention all relevant constraints (performance, compatibility, coding standards)
- Note any integration points with existing code

### Effective Comparisons

- Focus on meaningful differences, not stylistic preferences
- Highlight trade-offs (e.g., "Claude's approach prioritizes readability, Codex's prioritizes performance")
- Identify which approach is better for the specific use case
- Note if both approaches are valid for different scenarios

### Review Focus Areas

When requesting a review (not just comparison), ask Codex to focus on:
- Security vulnerabilities
- Edge cases and error handling
- Performance implications
- Maintainability and readability
- Best practices for the specific language/framework

### Token Efficiency

For very long code:
- Include only the most relevant sections
- Summarize boilerplate or standard patterns
- Focus on the novel or complex parts

See [references/prompting-guide.md](references/prompting-guide.md) for detailed prompting best practices.

## Robustness Features

### CLI Validation
Scripts automatically check if CLIs are available before attempting to call them, providing clear error messages if not found.

### Automatic Truncation
Large inputs are automatically truncated to prevent CLI overflow:
- Task descriptions truncated to 2000 chars
- Code solutions truncated to 5000 chars
- File/additional context truncated to 1000/2000 chars
- Truncation notices added to show what was cut

### Configurable Timeout
Default 60-second timeout can be customized via the `timeout` field in input JSON.

### Enhanced Error Handling
- Validates JSON input format
- Captures both stderr and partial stdout on failures
- Provides actionable error messages with suggestions
- Includes exit codes for debugging

## Error Handling

If the script returns an error:

**CLI Not Found:**
```
Error: Codex CLI not found in PATH
```
→ Install Codex and ensure it's available in your PATH

```
Error: Claude Code CLI not found in PATH
```
→ Install Claude Code and ensure it's available in your PATH

**Timeout Errors:**
```
Error: Codex CLI timed out after 60 seconds
```
→ Try increasing timeout in input JSON or reducing input size

**Input Errors:**
```
Error: Invalid JSON input
```
→ Check JSON syntax in your input file

**No Dependencies Required:**
- Scripts use subprocess to call CLI tools directly
- No API keys or Python packages needed
- Only requires standard library (subprocess, json, shutil)

## Cost Awareness

- Each comparison costs OpenAI API tokens (~1500-2500 tokens typically)
- Use for meaningful comparisons, not trivial code snippets
- Consider cost when comparing very long code (>500 lines)
- GPT-4 is more expensive but provides better reviews than GPT-3.5-turbo

## Example Usage

**User request:** "Compare your authentication implementation with what Codex would do"

**Claude's workflow:**
1. Gather the original task (implement JWT authentication)
2. Collect the code I generated (auth middleware, token validation)
3. Note file context (middleware/auth.js, routes/protected.js)
4. Create input JSON with all context
5. Call `scripts/call_codex.py`
6. Present formatted side-by-side comparison
7. Offer to implement any beneficial suggestions

## Limitations

- Codex doesn't have access to your local codebase (only what you share in context)
- Reviews are based on the context provided; incomplete context = incomplete review
- Both AI models can make mistakes; use human judgment for final decisions
- API costs apply for each comparison

## Model Selection

**OpenAI models** (modify `scripts/call_codex.py`):
- `o3-mini`: Default, latest and most capable for reasoning
- `gpt-4`: Previous generation, still excellent
- `gpt-4-turbo`: Faster variant

**Anthropic models** (modify `scripts/call_claude.py`):
- `claude-sonnet-4-5-20250929`: Default, latest Claude Sonnet 4.5
- `claude-opus-4-6`: Most capable Claude model (higher cost)
- `claude-haiku-4-5-20251001`: Fastest, budget-friendly option

The defaults (o3-mini and claude-sonnet-4-5) are recommended for best comparison quality.
