# Tailscale Node Monitor

A Python application to monitor Tailscale nodes from a Headscale server.

## Features

- CLI tool to display nodes in a formatted table
- GTK3 GUI desktop application with KDE integration
- Auto-refresh every 30 seconds
- Copy node information to clipboard by clicking
- Alternating row colors
- Offline nodes displayed in italic

## Installation

### Dependencies

```bash
# For CLI only
pip install requests

# For GUI
pip install requests
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0
```

### Configuration

Create a config file at `~/.config/tailscale_checker/token`:

```
TOKEN=your_headscale_api_token_here
```

On first run, the application will create this file automatically if it doesn't exist.

## Usage

### CLI

```bash
python tailscale_checker.py
```

### GUI

```bash
python3 tailscale_gui.py
```

Or use the launcher script:
```bash
./tailscale-checker-gui.sh
```

The GUI can also be launched from your desktop environment's application menu after the .desktop file is installed.

## Project Structure

- `tailscale_client.py` - Shared API and data handling
- `tailscale_checker.py` - CLI tool
- `tailscale_gui.py` - GTK3 GUI application
- `tailscale-checker-gui.sh` - Launcher script

## License

MIT