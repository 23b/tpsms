# tpsms fork for Archer MR600 v2

This repository is a fork of the upstream project at:
https://github.com/mosiiisom/tpsms

This README documents only fork-specific behavior and additions.

## Scope of this fork

This fork is specifically modified and tested with:

- Router model: TP-Link Archer MR600 v2
- Firmware: (EU)_V2_1.9.0

Compatibility with other models or firmware versions is not guaranteed by this fork documentation.

## Fork changes

This fork includes the following practical changes for the MR600 setup above:

- Authentication/request flow adjustments validated against MR600 v2 firmware (EU)_V2_1.9.0.
- HTTPS-first script defaults for local router access.
- New helper script: run_sms.sh.
- New automation script: pingpong.py.

## Script runner: run_sms.sh

Use run_sms.sh as the recommended entrypoint for this fork.

Supported commands:

- latest
- send
- pingpong

Examples:

```bash
ROUTER_IP="https://192.168.1.1" ROUTER_USERNAME="admin" ROUTER_PASSWORD="your_password" ./run_sms.sh latest
ROUTER_IP="https://192.168.1.1" ROUTER_USERNAME="admin" ROUTER_PASSWORD="your_password" ./run_sms.sh send +1234567890 "hello"
ROUTER_IP="https://192.168.1.1" ROUTER_USERNAME="admin" ROUTER_PASSWORD="your_password" ./run_sms.sh pingpong
```

What run_sms.sh does:

- Uses a local virtual environment folder named .venv_sys.
- Creates .venv_sys if it does not exist.
- Installs minimal runtime dependencies automatically if missing.
- On LibreSSL-based Python environments, enforces urllib3<2 to avoid NotOpenSSLWarning noise.

## .venv_sys setup (not part of the repository)

.venv_sys is a local environment and should not be committed.

Manual setup option:

```bash
/usr/bin/python3 -m venv .venv_sys
source .venv_sys/bin/activate
python -m pip install --upgrade pip
python -m pip install requests python-dotenv pycryptodome "urllib3<2"
```

After that, you can run scripts either directly or through run_sms.sh.

## pingpong.py

pingpong.py is an additional script in this fork that implements a simple Ping/Pong SMS automation flow.

High-level behavior:

1. Reads incoming SMS messages and finds the latest message whose content starts with the configured Ping text.
2. Reads sent SMS messages and finds the latest message exactly equal to the configured Pong text.
3. Sends a Pong reply only when needed:
- no previous Pong found, or
- Ping is newer than the latest Pong.

### Configuration

pingpong.py reads configuration from environment variables (with defaults):

- ROUTER_IP (default: https://192.168.1.1)
- ROUTER_USERNAME (default: admin)
- ROUTER_PASSWORD (required)
- PING_TEXT (default: Ping)
- PONG_TEXT (default: Pong)
- NOTIFY_ENABLED (default: False)
- NOTIFY_NUMBER (default: +1234567890)
- NOTIFY_SUCCESS (default: Automated Pong sent.)
- NOTIFY_FAILURE (default: Failed to send Pong message.)

CLI options:

- --ping
- --pong
- --notify
- --notify-number

Examples:

```bash
ROUTER_IP="https://192.168.1.1" ROUTER_USERNAME="admin" ROUTER_PASSWORD="your_password" ./run_sms.sh pingpong
ROUTER_IP="https://192.168.1.1" ROUTER_USERNAME="admin" ROUTER_PASSWORD="your_password" ./run_sms.sh pingpong --ping "Trigger" --pong "Reply"
ROUTER_IP="https://192.168.1.1" ROUTER_USERNAME="admin" ROUTER_PASSWORD="your_password" ./run_sms.sh pingpong --notify --notify-number +1234567890
```

## Notes

- This fork README intentionally avoids re-documenting upstream generic functionality.
- For original package background and broader context, refer to upstream:
  https://github.com/mosiiisom/tpsms