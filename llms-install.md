# Install LaunchYay

This is a remote MCP server. There is nothing to clone, build or start. It has no API key: the person signs in to LaunchYay in the browser (OAuth) and lets the client in.

1. Open the MCP settings of the client.
2. Add this server:

```json
{
  "mcpServers": {
    "launchyay": {
      "type": "streamableHttp",
      "url": "https://launchyay.com/mcp"
    }
  }
}
```

3. Start the sign-in that the client offers. The person signs in, or makes an account there, and presses "Let it in".
4. Check it: the server lists five tools, among them `start_launch` and `get_my_launches`. Call `get_my_launches` without arguments.
