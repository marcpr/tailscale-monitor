# Tailscale Node Monitor

A Python application to monitor Tailscale nodes from a Headscale server. Includes both a CLI tool and a GTK3 desktop application with KDE integration.

## Features

- **CLI Tool**: Display nodes in a formatted ASCII table
- **GTK3 GUI Desktop Application**: Modern desktop interface with KDE integration
- **Auto-refresh**: Automatically updates every 30 seconds
- **Click to Copy**: Click any cell to copy its content to clipboard
- **Visual Indicators**: Alternating row colors, offline nodes displayed in italic
- **Token Management**: Secure API token storage in config file

## Requirements

### Python Dependencies

```bash
pip install requests
```

### GUI Dependencies

```bash
# Debian/Ubuntu
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0

# Fedora
sudo dnf install python3-gobject pygobject3-base

# Arch Linux
sudo pacman -S python-gobject python-cairo gtk3
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/marcpr/tailscale-monitor.git
cd tailscale-monitor
```

### 2. Configure API Token

Create a config file at `~/.config/tailscale_checker/token`:

```bash
mkdir -p ~/.config/tailscale_checker
echo "TOKEN=your_headscale_api_token_here" > ~/.config/tailscale_checker/token
```

**Note**: On first run, the application will automatically create this file with a template if it doesn't exist.

### 3. Get Your API Token

1. Log in to your Headscale server
2. Navigate to API keys or user settings
3. Create a new API key
4. Copy the token to the config file

## Usage

### CLI Mode

```bash
python tailscale_checker.py
```

Output example:
```
| ID  || Machine Name      || Online || IP Addresses                   || Last Seen                        |
|----------------------------------------------------------------------------------------------------------|
| 8   || ai-brain          || True   || 100.64.0.8, fd7a:115c:a1e0::8  || 2026-05-17T19:54:04.003773011Z   |
...
```

### GUI Mode

```bash
python3 tailscale_gui.py
```

Or use the launcher script:
```bash
./tailscale-checker-gui.sh
```

The GUI can also be launched from your desktop environment's application menu (e.g., KDE Plasma, GNOME).

### GUI Features

| Feature | Description |
|---------|-------------|
| **Auto-refresh** | Updates every 30 seconds automatically |
| **Manual Refresh** | Click "Refresh Now" button |
| **Click to Copy** | Click any cell to copy its content to clipboard |
| **Column Display** | Shows ID, Machine Name, Online status, IPv4, IPv6, Last Seen |
| **Visual Styling** | Alternating row colors (white/gray), offline nodes in italic |
| **Status Bar** | Shows last update time |

## Configuration

### Config File Location

- Path: `~/.config/tailscale_checker/token`
- Format: `TOKEN=your_token_here`

### Changing Server URL

To change the Headscale server URL, edit `tailscale_client.py`:

```python
url = "https://your-headscale-server.example.com/api/v1/node?user=YourUser"
```

## Project Structure

```
tailscale-monitor/
├── tailscale_client.py      # Shared API and data handling
├── tailscale_checker.py     # CLI tool
├── tailscale_gui.py         # GTK3 GUI application
├── tailscale-checker-gui.sh # Launcher script
├── README.md                # This file
└── .gitignore               # Git ignore rules
```

### File Descriptions

| File | Description |
|------|-------------|
| `tailscale_client.py` | Contains API calls, token management, data parsing |
| `tailscale_checker.py` | CLI interface using tailscale_client |
| `tailscale_gui.py` | GTK3 desktop application |
| `tailscale-checker-gui.sh` | Shell script launcher for GUI |

## Security

- API tokens are stored in `~/.config/tailscale_checker/token`
- This directory is excluded from git (see `.gitignore`)
- Never commit your API token to version control

## Troubleshooting

### GUI doesn't start

```bash
# Check if GTK is installed
python3 -c "import gi; gi.require_version('Gtk', '3.0'); from gi.repository import Gtk; print('GTK OK')"
```

### Token not recognized

Ensure your config file contains exactly:
```
TOKEN=your_actual_token_here
```

### Connection errors

- Verify your Headscale server URL in `tailscale_client.py`
- Check network connectivity
- Verify API token is valid

## License

MIT License

## Contributing

Contributions welcome! Please open an issue or pull request on GitHub.