# LaunchYay: MCP server

Launch your own product on [LaunchYay](https://launchyay.com) from your assistant. It fills in your page from your site, you read it and say yes.

LaunchYay is a launch platform for founders: products launch together every Tuesday, people try them, vote and comment for a week, and each product keeps its own page. Launching is free with our badge on your home page.

- Address: `https://launchyay.com/mcp`
- Kind: remote, streamable HTTP. Nothing to install or run.
- Sign-in: OAuth, with your own LaunchYay account. No API key.
- How to add it, step by step: https://launchyay.com/assistants

This repository holds the description of the server, the settings to add it and two skills. The code of the site isn't here.

## Add it

**Claude Code**

```sh
claude mcp add --transport http launchyay https://launchyay.com/mcp
```

Then type `/mcp`, choose launchyay and sign in. Or as a plugin, which brings the server and both skills below:

```sh
claude plugin marketplace add LaunchYay/launchyay-mcp
claude plugin install launchyay@launchyay
```

**GitHub Copilot CLI**

```sh
copilot plugin marketplace add LaunchYay/launchyay-mcp
copilot plugin install launchyay@launchyay
```

It brings the server and both skills.

**Codex**

```sh
codex mcp add launchyay --url https://launchyay.com/mcp
```

It opens the page to sign in. If it doesn't, type `codex mcp login launchyay`.

**Claude and ChatGPT**

The steps stand on [launchyay.com/assistants](https://launchyay.com/assistants).

**Other clients**

A client works when it takes a remote server by its address and can sign in with OAuth, with a client ID metadata document. For a client that reads a settings file:

```json
{
  "mcpServers": {
    "launchyay": {
      "type": "http",
      "url": "https://launchyay.com/mcp"
    }
  }
}
```

## What you can say

- "Launch my product on LaunchYay: example.com"
- "How is my LaunchYay launch doing?"
- "Is my LaunchYay badge up?"

## Tools

| Tool | What it does | Changes something |
| --- | --- | --- |
| `start_launch` | Starts a launch from your website address and fills in its page. Nobody else sees it yet | makes a draft |
| `update_launch` | Changes the words of your page and hands it in for our yes | yes, after you confirm |
| `take_place` | Takes your free place | yes, after you confirm |
| `check_badge` | Looks at your home page now and says whether our badge counts there | no place is taken |
| `get_my_launches` | Your launches, what is still missing, and in your week the votes, comments and visits | no |

## What it can't do

It doesn't pay, vote, comment or take a page down, and it reaches only your own launches. Before it changes your page, hands it in or takes your place, it has to show you and ask. You end its access under Security in your account.

## The skills

Both are Agent Skills, for assistants that read `SKILL.md`.

**[`launch-readiness`](skills/launch-readiness/SKILL.md)** works in your repository, for a launch anywhere, without an account. A [small script](skills/launch-readiness/scripts/check_page.py) measures what strangers, chat apps and search engines get from your home page: the title, the share picture and its real size, `noindex`, `robots.txt`, the canonical address, the text without scripts, broken own links, words left over from a template. The skill then says where each finding usually comes from, and mends it after your yes. The script runs on its own too, with nothing but Python:

```sh
python3 skills/launch-readiness/scripts/check_page.py https://example.com
```

**[`launch-on-launchyay`](skills/launch-on-launchyay/SKILL.md)** says what to look at before you launch here, in which order the tools go, and how to put the badge in your site's code. It uses the server.

```sh
npx skills add LaunchYay/launchyay-mcp
```

## What leaves your computer

The script only opens the page you name, its share picture, its `robots.txt`, its icon and its own links, and sends nothing to us. The server gets what your assistant sends when it uses a tool: your website, and the words for your page. What we keep stands on the [privacy page](https://launchyay.com/privacy).

## Questions, or something wrong

Open an issue here, or write to hello@launchyay.com. The [rules](https://launchyay.com/rules), [terms](https://launchyay.com/terms) and [privacy](https://launchyay.com/privacy) stand on the site.

## Licence

The files in this repository are under the MIT licence. The licence doesn't cover the service itself.

## Listed on

[Claude Code Marketplace](https://www.claudemarketplace.net/mcp/launchyay), [OpenClaw Directory](https://openclawdir.com/plugins/launchyay-OYw6XQ)
