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
| DeepSeek API | `DEEPSEEK_API_KEY` | `deepseek-chat` |\n| ElevenLabs speech | `ELEVENLABS_API_KEY` | `eleven_multilingual_v2` |
| Fish Audio speech | `FISH_API_KEY`, `FISH_AUDIO_VOICE_ID` | `s2.1-pro-free` |

Optional model overrides use `NOIR_GEMINI_MODEL`, `NOIR_OPENAI_MODEL`,
`NOIR_CLAUDE_MODEL`, `NOIR_GROK_MODEL`, and `NOIR_DEEPSEEK_MODEL`.

On Windows PowerShell, for example, set a key for future sessions with:\n\n```powershell\nsetx GEMINI_API_KEY "YOUR_GEMINI_API_KEY"\n```\n\nClose and reopen N.O.I.R. after setting it. To test in the current PowerShell window only, use `$env:GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"` before launching the backend. Never paste a real key into GitHub source files or a chat.\n\nSelect the provider in Settings → Intelligence Provider. Selecting a hosted provider is an explicit opt-in for subsequent chat turns until you switch back to Local Ollama. The selected provider receives the prompt and any included memory context. Gemini requests ask the Gemini API to use Google Search grounding. The local Ollama provider remains the default and does not require a key.

The provider readiness endpoint is `GET /api/v1/providers`. It reports whether a
credential is configured, never the credential itself.

## Products without a supported model API adapter

Meta Muse, Google Antigravity, and Claude Code are not presented as connected
hosted model APIs. Meta Muse and Antigravity do not currently expose a supported
public chat inference API adapter for this integration. Claude Code is a developer
CLI rather than the Claude hosted API; it requires a separate local, permissioned
tool-execution integration. N.O.I.R. deliberately returns an unsupported-provider
error instead of fabricating a connection or response.
