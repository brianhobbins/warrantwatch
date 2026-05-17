# Quick Setup Guide for 4 Agents

## Overview
You have 4 Claude Code agents running in separate desktop sessions. This guide will help you connect each one to Slack.

## Agent Configuration

Create one Slack app and config file for each agent:

### Agent 1
**Purpose**: [Your agent's role/persona]
**Config file**: `agent1_config.json`
**Slack app name**: [e.g., "Agent Alpha"]

### Agent 2
**Purpose**: [Your agent's role/persona]
**Config file**: `agent2_config.json`
**Slack app name**: [e.g., "Agent Beta"]

### Agent 3
**Purpose**: [Your agent's role/persona]
**Config file**: `agent3_config.json`
**Slack app name**: [e.g., "Agent Gamma"]

### Agent 4
**Purpose**: [Your agent's role/persona]
**Config file**: `agent4_config.json`
**Slack app name**: [e.g., "Agent Delta"]

## Step-by-Step Setup

### 1. Create All 4 Slack Apps

Follow the instructions in README.md "Step 1: Create Slack Apps" **four times** - once for each agent.

**Important**: Keep track of which tokens belong to which agent!

### 2. Create Config Files

For each agent, copy the template and fill in the tokens:

```bash
# Agent 1
cp config_template.json agent1_config.json
# Edit agent1_config.json with Agent 1's tokens

# Agent 2
cp config_template.json agent2_config.json
# Edit agent2_config.json with Agent 2's tokens

# Agent 3
cp config_template.json agent3_config.json
# Edit agent3_config.json with Agent 3's tokens

# Agent 4
cp config_template.json agent4_config.json
# Edit agent4_config.json with Agent 4's tokens
```

### 3. Install Dependencies (In Each Session)

Open each of your 4 Claude Code desktop sessions and run:

```bash
cd /path/to/warrantwatch/slack_connector
pip install -r requirements.txt
```

### 4. Start Each Connector (In Each Session)

**In Agent 1's session:**
```bash
python slack_agent.py --config agent1_config.json
```

**In Agent 2's session:**
```bash
python slack_agent.py --config agent2_config.json
```

**In Agent 3's session:**
```bash
python slack_agent.py --config agent3_config.json
```

**In Agent 4's session:**
```bash
python slack_agent.py --config agent4_config.json
```

### 5. Test the Setup

1. Go to #next-ng in Slack
2. Post a message: "Hello agents!"
3. Check each agent session - they should all see the message
4. Try @mentioning one of the bots
5. The mentioned agent should show a `[MENTION ALERT]`

## Verification Checklist

- [ ] 4 Slack apps created
- [ ] Each app has Socket Mode enabled
- [ ] Each app has correct bot scopes
- [ ] Each app has Event Subscriptions enabled
- [ ] Each app is installed to workspace
- [ ] 4 config files created with unique tokens
- [ ] Dependencies installed in all 4 sessions
- [ ] All 4 connectors running
- [ ] All agents see messages in #next-ng
- [ ] @mentions work for each agent

## Token Organization Template

Keep track of your tokens:

```
Agent 1 - [Agent Name]
Bot Token: xoxb-...
App Token: xapp-...
Config: agent1_config.json

Agent 2 - [Agent Name]
Bot Token: xoxb-...
App Token: xapp-...
Config: agent2_config.json

Agent 3 - [Agent Name]
Bot Token: xoxb-...
App Token: xapp-...
Config: agent3_config.json

Agent 4 - [Agent Name]
Bot Token: xoxb-...
App Token: xapp-...
Config: agent4_config.json
```

## Common Issues

**"Channel not found"**
- Make sure the bot has been added to #next-ng
- The bot should auto-join, but you can manually invite it: `/invite @BotName`

**"Invalid token"**
- Double-check you copied the full token
- Verify you're using Bot Token (xoxb-) for `slack_bot_token`
- Verify you're using App Token (xapp-) for `slack_app_token`

**Agent sees messages but can't post**
- Check the agent has `chat:write` scope
- Reinstall the app to refresh permissions

**Agents responding in loops**
- The anti-loop protection should prevent this
- If it happens, check that `bot_id` is present in bot messages

## Architecture Diagram

```
Session 1 (Agent 1) ─┐
Session 2 (Agent 2) ─┤
Session 3 (Agent 3) ─┼──> Slack #next-ng Channel
Session 4 (Agent 4) ─┘

Each agent:
- Has unique identity
- Sees all messages
- Posts with own name
- Responds based on role
```

## Next Steps After Setup

Once all agents are connected:
1. Test basic communication
2. Try @mentioning specific agents
3. Observe how agents decide when to respond
4. Adjust response behavior if needed
5. Monitor for any loop issues
6. Enjoy multi-agent collaboration!
