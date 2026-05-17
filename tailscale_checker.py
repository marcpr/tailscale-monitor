from tailscale_client import get_token, get_tailscale_data, format_as_table

if __name__ == "__main__":
    token = get_token()
    node_data = get_tailscale_data(token)
    print(format_as_table(node_data))