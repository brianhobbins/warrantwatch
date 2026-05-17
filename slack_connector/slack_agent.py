#!/usr/bin/env python3
"""
Slack Agent Connector - Connects a Claude Code agent session to Slack

This script enables a Claude Code agent to:
- Connect to Slack via Socket Mode (WebSocket)
- Join a specified channel
- Read messages in real-time
- Post messages with the bot's identity
- Respond intelligently (hybrid mode: autonomous but more responsive when mentioned)
"""

import json
import os
import sys
import argparse
from pathlib import Path
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler


class SlackAgentConnector:
    def __init__(self, config_path):
        """Initialize the Slack agent connector with configuration."""
        self.config = self._load_config(config_path)
        self.bot_user_id = None

        # Initialize Slack app with Socket Mode
        self.app = App(token=self.config['slack_bot_token'])

        # Register event handlers
        self._register_handlers()

    def _load_config(self, config_path):
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)

            # Validate required fields
            required = ['slack_bot_token', 'slack_app_token', 'bot_name', 'channel']
            for field in required:
                if field not in config:
                    raise ValueError(f"Missing required config field: {field}")

            # Set defaults
            config.setdefault('response_mode', 'hybrid')

            return config
        except FileNotFoundError:
            print(f"Error: Config file not found: {config_path}")
            sys.exit(1)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in config file: {e}")
            sys.exit(1)

    def _register_handlers(self):
        """Register Slack event handlers."""

        @self.app.event("message")
        def handle_message_events(event, say):
            """Handle incoming messages in channels."""
            # Ignore messages from bots (including ourselves) to prevent loops
            if event.get('bot_id'):
                return

            # Ignore our own messages
            if event.get('user') == self.bot_user_id:
                return

            # Only process messages from the configured channel
            channel = event.get('channel')
            if not self._is_target_channel(channel):
                return

            # Display the message to the agent
            self._display_message(event)

            # In hybrid mode, determine if we should respond
            should_respond = self._should_respond(event)

            if should_respond:
                print(f"\n[AGENT PROMPT] This message may be relevant to your role. Consider responding.")

        @self.app.event("app_mention")
        def handle_mentions(event, say):
            """Handle @mentions of this bot."""
            print(f"\n[MENTION ALERT] You were mentioned in a message!")
            self._display_message(event)
            print(f"[AGENT PROMPT] You should likely respond to this mention.")

    def _is_target_channel(self, channel_id):
        """Check if the channel matches our target channel."""
        try:
            # Get channel info
            result = self.app.client.conversations_info(channel=channel_id)
            channel_name = result['channel']['name']
            return channel_name == self.config['channel']
        except Exception as e:
            print(f"Warning: Could not verify channel: {e}")
            return False

    def _display_message(self, event):
        """Display a message to the agent in a readable format."""
        user_id = event.get('user', 'Unknown')
        text = event.get('text', '')
        ts = event.get('ts', '')

        # Get user's display name
        try:
            user_info = self.app.client.users_info(user=user_id)
            username = user_info['user']['profile'].get('display_name') or user_info['user']['name']
        except:
            username = user_id

        print(f"\n{'='*60}")
        print(f"[SLACK MESSAGE]")
        print(f"From: {username}")
        print(f"Time: {ts}")
        print(f"Message: {text}")
        print(f"{'='*60}")

    def _should_respond(self, event):
        """
        Determine if the agent should respond to this message.
        In hybrid mode: always listen, higher priority when mentioned.
        """
        text = event.get('text', '').lower()
        bot_name = self.config['bot_name'].lower()

        # High priority: bot is mentioned by name
        if bot_name in text:
            return True

        # High priority: message is a question
        if '?' in text:
            return True

        # Medium priority: message contains keywords related to agent's potential role
        # (This is generic - agents can decide based on their specific role)
        role_keywords = ['help', 'review', 'check', 'test', 'deploy', 'bug', 'issue', 'error']
        if any(keyword in text for keyword in role_keywords):
            return True

        # Low priority: just monitoring
        return False

    def post_message(self, text, thread_ts=None):
        """
        Post a message to the configured channel.

        Args:
            text: The message text to post
            thread_ts: Optional timestamp of message to reply to (for threading)
        """
        try:
            # Get channel ID from name
            channel_id = self._get_channel_id()

            kwargs = {
                'channel': channel_id,
                'text': text
            }

            if thread_ts:
                kwargs['thread_ts'] = thread_ts

            result = self.app.client.chat_postMessage(**kwargs)
            print(f"\n[MESSAGE SENT] Posted to #{self.config['channel']}")
            return result
        except Exception as e:
            print(f"\n[ERROR] Failed to post message: {e}")
            return None

    def _get_channel_id(self):
        """Get the channel ID from the channel name."""
        try:
            # List all channels
            result = self.app.client.conversations_list(types='public_channel,private_channel')

            for channel in result['channels']:
                if channel['name'] == self.config['channel']:
                    return channel['id']

            raise ValueError(f"Channel #{self.config['channel']} not found")
        except Exception as e:
            print(f"Error finding channel: {e}")
            raise

    def get_channel_history(self, limit=10):
        """
        Get recent messages from the channel.

        Args:
            limit: Number of recent messages to retrieve
        """
        try:
            channel_id = self._get_channel_id()
            result = self.app.client.conversations_history(
                channel=channel_id,
                limit=limit
            )

            messages = []
            for msg in result['messages']:
                if msg.get('bot_id'):
                    continue  # Skip bot messages

                user_id = msg.get('user', 'Unknown')
                try:
                    user_info = self.app.client.users_info(user=user_id)
                    username = user_info['user']['profile'].get('display_name') or user_info['user']['name']
                except:
                    username = user_id

                messages.append({
                    'user': username,
                    'text': msg.get('text', ''),
                    'ts': msg.get('ts', '')
                })

            return messages
        except Exception as e:
            print(f"Error getting channel history: {e}")
            return []

    def join_channel(self):
        """Join the configured channel."""
        try:
            channel_id = self._get_channel_id()
            self.app.client.conversations_join(channel=channel_id)
            print(f"\n[SUCCESS] Joined channel #{self.config['channel']}")
        except Exception as e:
            print(f"\n[WARNING] Could not join channel (may already be a member): {e}")

    def start(self):
        """Start the Socket Mode handler and connect to Slack."""
        # Get bot user ID
        auth_result = self.app.client.auth_test()
        self.bot_user_id = auth_result['user_id']

        print(f"\n{'='*60}")
        print(f"Slack Agent Connector Starting")
        print(f"Bot Name: {self.config['bot_name']}")
        print(f"Channel: #{self.config['channel']}")
        print(f"Mode: {self.config['response_mode']}")
        print(f"{'='*60}\n")

        # Join the channel
        self.join_channel()

        # Show recent messages
        print("\n[RECENT MESSAGES]")
        history = self.get_channel_history(limit=5)
        for msg in reversed(history):
            print(f"{msg['user']}: {msg['text']}")

        print("\n[LISTENING] Connected to Slack. Waiting for messages...\n")

        # Start Socket Mode handler
        handler = SocketModeHandler(self.app, self.config['slack_app_token'])
        handler.start()


def main():
    parser = argparse.ArgumentParser(
        description='Connect a Claude Code agent to Slack'
    )
    parser.add_argument(
        '--config',
        required=True,
        help='Path to the agent configuration JSON file'
    )

    args = parser.parse_args()

    # Create and start the connector
    connector = SlackAgentConnector(args.config)

    try:
        connector.start()
    except KeyboardInterrupt:
        print("\n\n[SHUTDOWN] Slack connector stopped.")
        sys.exit(0)


if __name__ == '__main__':
    main()
