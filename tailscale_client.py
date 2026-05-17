import requests
import sys
import os
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "tailscale_checker"
CONFIG_FILE = CONFIG_DIR / "token"


def get_token():
    if not CONFIG_FILE.exists():
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        CONFIG_FILE.write_text("TOKEN=your_token_here\n")
        raise ValueError(f"Config file created at: {CONFIG_FILE}\nPlease edit this file and add your API token.")

    content = CONFIG_FILE.read_text().strip()
    if not content.startswith("TOKEN="):
        raise ValueError(f"Config file at {CONFIG_FILE} must contain 'TOKEN=your_token_here'")

    token = content[6:].strip()
    if not token or token == "your_token_here":
        raise ValueError(f"Please add your actual API token to {CONFIG_FILE}")

    return token


def get_tailscale_data(token):
    url = "https://headscale.marct3ch.duckdns.org/api/v1/node?user=Marc"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        parsed_data = []
        for node in data.get("nodes", []):
            ips = node.get("ipAddresses", ["N/A"])
            ip_str = ", ".join(ips)
            first_ip = ips[0] if ips else "N/A"
            parsed_data.append({
                "ID": node.get("id", "N/A"),
                "Machine Name": node.get("name", "N/A"),
                "Online": node.get("online", "N/A"),
                "IP Addresses": ip_str,
                "First IP": first_ip,
                "Last Seen": node.get("lastSeen", "N/A")
            })

        parsed_data.sort(key=lambda x: (not x["Online"], x["Machine Name"]))
        return parsed_data
    except requests.exceptions.RequestException as e:
        return [{"Error": f"Failed to fetch data: {e}"}]


def format_as_table(data):
    if not data or "Error" in data[0]:
        return f"Error fetching data: {data[0].get('Error', 'Unknown error')}"

    headers = ["ID", "Machine Name", "Online", "IP Addresses", "Last Seen"]
    
    column_widths = [3, 17, 6, 30, 32]
    
    header_line = ""
    for i, header in enumerate(headers):
        header_line += f"| {header:<{column_widths[i]}} |"
    table_output = [header_line]
    table_output.append(f"|{'-' * (sum(column_widths) + 3*6)}|")

    for row in data:
        row_line = ""
        for i, item in enumerate([row["ID"], row["Machine Name"], str(row["Online"]), row["IP Addresses"], row["Last Seen"]]):
            row_line += f"| {item:<{column_widths[i]}} |"
        table_output.append(row_line)

    return "\n".join(table_output)