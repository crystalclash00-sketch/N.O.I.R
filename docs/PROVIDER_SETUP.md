# N.O.I.R. hosted provider setup

N.O.I.R. keeps provider credentials on the backend host. Never put provider keys in
frontend source, GitHub commits, screenshots, or chat messages.

Set only the credentials for providers you have access to in the environment used
to launch the backend:

| Provider | Environment variable | Default model |
| --- | --- | --- |
| Google Gemini (Google Search grounding enabled for Gemini requests) | `GEMINI_API_KEY` | `gemini-2.5-flash` |
| OpenAI / ChatGPT API | `OPENAI_API_KEY` | `gpt-4.1-mini` |
| Anthropic Claude API | `ANTHROPIC_API_KEY` | `claude-sonnet-4-20250514` |
| xAI Grok API | `XAI_API_KEY` | `grok-3-mini` |
| DeepSeek API | `DEEPSEEK_API_KEY` | `deepseek-chat` |

Optional model overrides use `NOIR_GEMINI_MODEL`, `NOIR_OPENAI_MODEL`,
`NOIR_CLAUDE_MODEL`, `NOIR_GROK_MODEL`, and `NOIR_DEEPSEEK_MODEL`.

After setting environment variables, restart N.O.I.R. Select the provider in
Settings → Intelligence Provider. External requests require explicit user selection
and consent; the selected provider receives the prompt and any included memory
context. The local Ollama provider remains the default and does not require a key.

The provider readiness endpoint is `GET /api/v1/providers`. It reports whether a
credential is configured, never the credential itself.

## Products without a supported model API adapter

Meta Muse, Google Antigravity, and Claude Code are not presented as connected
hosted model APIs. Meta Muse and Antigravity do not currently expose a supported
public chat inference API adapter for this integration. Claude Code is a developer
CLI rather than the Claude hosted API; it requires a separate local, permissioned
tool-execution integration. N.O.I.R. deliberately returns an unsupported-provider
error instead of fabricating a connection or response.
