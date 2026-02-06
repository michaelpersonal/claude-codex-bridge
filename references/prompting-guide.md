# AI-to-AI Prompting Guide

## Effective Prompts for Bidirectional Code Comparison and Review

This guide works for both directions: Claude calling Codex/o3-mini, or Codex calling Claude.

### Core Principles

1. **Provide Complete Context**: Include the original task, code, and relevant file information
2. **Be Specific About What You Want**: Comparison, review, alternative approaches, or all three
3. **Include Constraints**: Language, framework, performance requirements, coding standards
4. **Ask for Structured Output**: Request specific sections for easier comparison

### Prompt Template Structure

```
ORIGINAL TASK: [What was requested]
CLAUDE'S SOLUTION: [The code generated]
FILE CONTEXT: [Files modified, their purpose]
CONSTRAINTS: [Language, frameworks, requirements]

Please provide:
1. Your alternative solution
2. Code review of Claude's approach
3. Key differences
4. Recommendations
```

### Best Practices

**For Comparisons:**
- Include the original user request verbatim
- Show complete code, not snippets (unless very long)
- Mention any architectural decisions made
- Specify the programming paradigm (OOP, functional, etc.)

**For Reviews:**
- Ask for specific review criteria: security, performance, maintainability, readability
- Include surrounding code context if the solution integrates with existing code
- Mention any testing requirements or edge cases to consider

**For Alternative Approaches:**
- Specify if you want a completely different approach or refinements
- Include any performance or scalability requirements
- Mention if there are multiple valid patterns (e.g., "should this use hooks or class components?")

### Common Pitfalls to Avoid

1. **Too Little Context**: Codex can't provide meaningful review without understanding the problem
2. **Ambiguous Requests**: "Review this code" is less effective than "Review for security vulnerabilities and edge cases"
3. **Missing Constraints**: Not mentioning the tech stack can lead to irrelevant suggestions
4. **Too Much Unrelated Context**: Keep it focused on the specific task

### Example Prompts

#### Good Comparison Prompt
```
TASK: Create a function to validate email addresses with custom domain restrictions
CLAUDE'S SOLUTION: [code using regex]
CONSTRAINTS: Python 3.10+, must handle international domains, performance critical
Please provide an alternative approach and compare trade-offs.
```

#### Good Review Prompt
```
TASK: Add authentication middleware to Express.js API
CLAUDE'S SOLUTION: [middleware code]
FILE CONTEXT: app.js (main Express app), routes/api.js (API routes)
Please review for: security vulnerabilities, error handling, edge cases with token expiration
```

### Model Selection

**OpenAI Models:**
- **o3-mini**: Latest reasoning model, excellent for code review (recommended default)
- **gpt-4**: Previous generation, still very capable
- **gpt-4-turbo**: Faster variant

**Anthropic Models:**
- **claude-sonnet-4-5**: Balanced performance and cost (recommended default)
- **claude-opus-4-6**: Most capable, best for complex reviews
- **claude-haiku-4-5**: Fastest, budget-friendly option

### Token Considerations

- Average review: 500-1500 tokens
- Complex comparison with alternatives: 1500-2500 tokens
- Keep prompts under 3000 tokens for cost efficiency
- Truncate very long code to relevant sections
