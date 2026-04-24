# J.A.R.V.I.S. Supported Voice Intents

This document lists the currently mapped intents in the `CognitiveRouter`.

| Category | Voice Command Pattern | Action |
| :--- | :--- | :--- |
| **YouTube** | "watch this video", "youtube" | Ingests a tutorial URL, parses tasks, and executes them. |
| **Content** | "generate news", "create video" | Triggers the daily tech news pipeline with music mixing. |
| **System** | "health", "status", "cpu", "ram" | Reports local PC hardware metrics. |
| **Monitoring** | "netdata", "alerts", "sensors" | Fetches active alarms from local Netdata instance. |
| **Web** | "open browser", "research", "search" | Launches Playwright to browse the web for data. |
| **Desktop** | "click", "type", "press" | Manipulates the OS GUI using PyAutoGUI. |
| **Teaching** | "teach me", "screen record", "tutorial" | Starts FFmpeg recording and activates observation mode. |
| **Automation** | "run playbook", "ansible" | Triggers local infrastructure automation playbooks. |
| **Agency** | "software company", "metagpt" | Starts a multi-agent project lifecycle. |
| **Coding** | "code this", "openhands", "opendevin" | Delegates autonomous coding to OpenHands. |
| **Audit** | "audit repo", "openclaw" | Runs a deep security/lint audit on a GitHub repo. |
| **SaaS** | "deploy", "vercel", "linear", "task" | Interfaces with the Foot Clan backend for SaaS ops. |
| **Social** | "post to", "tweet", "social media" | Automated posting via Composio MCP tools. |
| **Memory** | "remember", "forget", "pi agent" | Interacts with Paperclip/Pi Agent for long-term memory. |

---
*Note: These patterns are case-insensitive and can be triggered mid-sentence.*
