# PaperScout

A daily arXiv digest, delivered to your Telegram. PaperScout fetches new papers, ranks them by relevance to your interests using AI, and sends a curated 5-paper digest. Reply to any paper for a deeper summary. Built as an [OpenClaw](https://openclaw.com) skill.

## How it works

1. **Tell it your interests** — describe what you work on in plain language
2. **Get a daily digest** — 5 papers ranked by relevance, sent as Telegram messages
3. **Deep dive** — reply to any paper for a full AI-generated summary
4. **Adjust over time** — "more like this", "add NLP", "follow Yann LeCun"

## Setup

### Prerequisites

- Python 3.8+ (uses only standard library — zero pip installs)
- A Telegram account
- [OpenClaw](https://openclaw.com) installed and running

### Steps

1. Create a Telegram bot via [@BotFather](https://t.me/BotFather) and copy the token

2. Add the bot token to your OpenClaw config (`openclaw.json`):
   ```json
   {
     "channels": {
       "telegram": {
         "enabled": true,
         "botToken": "YOUR_BOT_TOKEN"
       }
     }
   }
   ```

3. Link PaperScout into OpenClaw:
   ```bash
   ln -s /path/to/paperscout ~/.openclaw/workspace/skills/paperscout
   ```

4. Start OpenClaw:
   ```bash
   openclaw start
   ```

5. Message your bot on Telegram — say **"papers"** and it walks you through setup

## Project structure

```
├── SKILL.md               # Agent behavior spec (commands, formatting)
├── config.json             # Your preferences (topics, authors, frequency)
├── fetch_papers.py         # Queries arXiv API for new papers
├── rank_and_summarize.py   # Builds ranking prompt for the LLM
├── deep_dive.py            # Retrieves full paper details
└── latest_digest.json      # Cached results from last fetch
```

## Configuration

Copy `config.example.json` to `config.json` and edit your interests:

```json
{
  "topics": ["reinforcement learning", "LLM agents", "tool use"],
  "authors": ["Yann LeCun"],
  "categories": ["cs.AI", "cs.LG"],
  "frequency": "daily",
  "active": true
}
```

Or just message the bot — it'll ask for your interests on first run.

## Commands

| Command | What it does |
|---|---|
| `papers` / `what's new` | Fetch and deliver today's digest |
| Reply to a paper | Get a full AI-generated summary |
| `add [topic]` | Add a research interest |
| `remove [topic]` | Remove a topic |
| `follow [author]` | Track an author's new papers |
| `more like this` | Boost similar papers |
| `less like this` | Suppress similar papers |
| `daily` / `weekly` | Change digest frequency |
| `pause` / `resume` | Stop or restart digests |
