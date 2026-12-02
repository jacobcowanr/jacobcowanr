<img src="assets/header.svg" width="100%" alt="Jacob Cowan. InfinityKeys: one vault, one key, every AI provider.">

### [InfinityKeys](https://github.com/jacobcowanr/InfinityKeys)

A local, encrypted API-key vault for macOS, with a built-in gateway and MCP server for your AI agents.

- **Encrypted local vault** for your API keys, with live health checks for every key.
- **One universal key** that fails over between providers inside the same request.
- **A local gateway and an MCP server**, so agents use keys without you pasting them around.
- **Per-agent keys** with budgets, expiry and revoke, a local audit trail, and an approval prompt before an agent can read a raw secret.
- **Nothing leaves your Mac** except the requests you send to the providers you chose.

<a href="https://github.com/jacobcowanr/InfinityKeys"><img src="https://github.com/jacobcowanr/InfinityKeys/raw/main/docs/screenshots/vault.png" width="100%" alt="The InfinityKeys vault window, showing demo keys with their health status."></a>

Get started: clone [InfinityKeys](https://github.com/jacobcowanr/InfinityKeys), then run `npm ci && npm start`. MIT licensed. macOS only.
