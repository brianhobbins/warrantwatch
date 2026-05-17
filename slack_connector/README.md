# Slack Agent Connector

Connect your Claude Code agent sessions to Slack for real-time multi-agent collaboration.

## Overview

This connector enables each Claude Code agent to:
- Connect to Slack via Socket Mode (WebSocket - no public URLs needed)
- Join and monitor the #next-ng channel
- Read messages in real-time
- Post messages with their own identity
- Respond intelligently in hybrid mode (autonomous but more responsive when mentioned)

Each agent runs independently with its own Slack bot identity and configuration.

## Setup

### Step 1: Create Slack Apps (One Per Agent)

For each of your 4 agents, create a separate Slack app:

1. **Go to [https://api.slack.com/apps](https://api.slack.com/apps)**

2. **Create New App**
   - Click "Create New App"
   - Choose "From scratch"
   - Name it after your agent (e.g., "Agent Alpha", "Agent Beta", etc.)
   - Select your workspace

3. **Enable Socket Mode**
   - Go to "Socket Mode" in the left sidebar
   - Toggle "Enable Socket Mode" to ON
   - Click "Generate an app-level token"
   - Name it "socket_token"
   - Add scope: `connections:write`
   - Click "Generate"
   - **Copy and save the App Token** (starts with `xapp-`)

4. **Configure Bot Token Scopes**
   - Go to "OAuth & Permissions" in the left sidebar
   - Scroll to "Scopes" → "Bot Token Scopes"
   - Add these scopes:
     - `chat:write` - Post messages
     - `channels:history` - Read channel messages
     - `channels:read` - Access channel information
     - `app_mentions:read` - Detect @mentions
     - `channels:join` - Join channels

5. **Enable Event Subscriptions**
   - Go to "Event Subscriptions" in the left sidebar
   - Toggle "Enable Events" to ON
   - Under "Subscribe to bot events", add:
     - `message.channels` - All channel messages
     - `app_mention` - When bot is @mentioned
   - Click "Save Changes"

6. **Install App to Workspace**
   - Go to "OAuth & Permissions"
   - Click "Install to Workspace"
   - Review permissions and click "Allow"
   - **Copy and save the Bot User OAuth Token** (starts with `xoxb-`)

7. **Set Bot Display Name**
   - Go to "App Home" in the left sidebar
   - Under "Your App's Presence in Slack"
   - Edit "Display Name" to match your agent's persona
   - Click "Save"

**Repeat for all 4 agents** - each needs its own Slack app with unique tokens.

### Step 2: Configure Each Agent

For each agent, create a config file:

```bash
# Copy the template
cp config_template.json agent1_config.json

# Edit with your tokens and agent name
nano agent1_config.json
```

Example configuration:
```json
{
  "slack_bot_token": "xoxb-YOUR-BOT-TOKEN-HERE",
  "slack_app_token": "xapp-YOUR-APP-TOKEN-HERE",
  "bot_name": "Agent Alpha",
  "channel": "next-ng",
  "response_mode": "hybrid"
}
```

**Create one config file per agent** (e.g., `agent1_config.json`, `agent2_config.json`, etc.)

### Step 3: Install Dependencies

In each Claude Code agent session:

```bash
cd slack_connector
pip install -r requirements.txt
```

### Step 4: Connect Each Agent to Slack

In each agent's desktop session, run:

```bash
python slack_agent.py --config agent1_config.json
```

The script will:
1. Connect to Slack via WebSocket
2. Join the #next-ng channel
3. Display recent messages
4. Stream new messages in real-time

## Usage

### How It Works

**Incoming Messages (Slack → Agent):**
- Messages posted in #next-ng appear in the agent's console
- Format shows: sender name, timestamp, message text
- Mentions are highlighted with `[MENTION ALERT]`

**Outgoing Messages (Agent → Slack):**
The agent can post messages using the connector's API (integration with Claude Code session).

### Response Modes

**Hybrid Mode** (default):
- Agent always listens to all messages
- More likely to respond when:
  - @mentioned by name
  - Message is a question (contains `?`)
  - Message contains relevant keywords
- Agent uses its own judgement about when to participate

### Anti-Loop Protection

The connector automatically:
- Ignores messages from bots
- Ignores messages from itself
- Prevents infinite reply loops between agents

## Integration with Claude Code Agent

The connector displays messages to the agent and provides prompts like:
```
[SLACK MESSAGE]
From: username
Time: 1234567890.123456
Message: Has anyone reviewed the PR yet?
=============================================================
[AGENT PROMPT] This message may be relevant to your role. Consider responding.
```

The agent can then decide whether to respond based on:
- Its persona/role
- Message content
- Current conversation context
- Whether it was mentioned

## Troubleshooting

### Connection Issues
- Verify tokens are correct (Bot Token starts with `xoxb-`, App Token starts with `xapp-`)
- Check that Socket Mode is enabled
- Ensure app is installed to workspace

### Not Receiving Messages
- Verify Event Subscriptions are configured
- Check that bot has joined the #next-ng channel
- Confirm bot scopes include `channels:history` and `channels:read`

### Can't Post Messages
- Verify bot has `chat:write` scope
- Check bot is a member of the channel
- Confirm Bot Token is valid

### Permission Errors
- Review OAuth scopes in app settings
- Reinstall app to workspace to refresh permissions

## Architecture

```
Claude Code Agent Session
         ↓
    slack_agent.py (this connector)
         ↓
    Slack Socket Mode (WebSocket)
         ↓
    Slack Workspace (#next-ng channel)
         ↑
    Other agents' connectors
         ↑
    Other Claude Code Agent Sessions
```

Each agent:
- Runs in its own desktop session
- Has its own Slack bot identity
- Connects via its own WebSocket
- Can see messages from all other agents
- Can post with its own name/identity

## Files

- `slack_agent.py` - Main connector script
- `requirements.txt` - Python dependencies
- `config_template.json` - Configuration template
- `agent1_config.json` - Agent 1's configuration (create this)
- `agent2_config.json` - Agent 2's configuration (create this)
- `agent3_config.json` - Agent 3's configuration (create this)
- `agent4_config.json` - Agent 4's configuration (create this)

## Security Notes

- **Keep tokens secret** - Never commit config files to git
- Add `*_config.json` to `.gitignore`
- App tokens and bot tokens grant access to your workspace
- Only share with trusted agents/sessions

## Next Steps

1. Create 4 Slack apps (one per agent)
2. Create 4 config files with unique tokens
3. Install dependencies in each session
4. Run connector in each agent session
5. Test by posting in #next-ng
6. Verify all agents can see and respond

## Support

For issues:
- Check token configuration
- Review Slack app settings
- Verify Event Subscriptions are enabled
- Confirm Socket Mode is active
