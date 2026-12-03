# Selected builders and connection boundaries

Checked against official documentation on 15 October 2026. Recheck before installing connectors because endpoints, scopes, pricing and plan availability can change.This release targets Claude Code only. Skill installation does not install the assistant itself or sign in to a service.

## Figma

Use for design references, tokens, components and layout context. Benefit: implement supplied designs more consistently. This is a design tool, not the application's backend architect. Official remote server: https://mcp.figma.com/mcp . Claude Code's documented preferred option is its official Figma plugin; manual alternative: claude mcp add --scope user --transport http figma https://mcp.figma.com/mcp . Authenticate through /mcp in Claude.This release targets Claude Code only. Local terminal installation does not automatically configure a separate hosted ChatGPT session.

https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/

## Framer

Use for an explicitly selected Framer site, canvas, components and CMS. Benefit: editable visual page work. Setup: npx @framer/agent setup ; then use /framer and authorize the actual project. This is an optional network package execution, not performed by this installer. Confirm current runtime requirements with official docs. It does not turn a Next.js repository into a Framer canvas. Some site settings and analytics are unavailable through external agents.

https://www.framer.com/help/articles/use-external-agents-with-framer/
https://www.framer.com/agents/external/

## Webflow

Use only for an authorized Webflow project. Benefit: responsive layouts, variables, components and CMS work through its official MCP tools. Follow current setup instructions and inspect actual tool availability. Webflow roles and plan limitations still apply. It is a separate publishing/CMS platform; do not migrate the user's Firestore application to it automatically.

https://developers.webflow.com/mcp/reference/overview

## Builder Code

Use when an authorized Builder organization and compatible repository workflow are available. Benefit: generate and iterate using the organization's design systems and project branches. Official HTTP MCP endpoint: https://mcp.builder.io/mcp/fusion . OAuth selects an organization. Verify identity and project before starting an agent run; record run ID and monitor to completion. This installer does not configure the endpoint or authorize repository sharing. Use the client's current MCP setup workflow.

https://www.builder.io/c/docs/fusion-mcp-server

## v0

Use as an optional source of UI drafts and existing-repository iterations. Benefit: another implementation draft to evaluate against the existing Next.js design and behavior. GitHub import and project permissions are separate. Open v0's official application and import only an authorized repository, then review branch diffs. No v0 API or MCP connection is installed or assumed by this package. Do not deploy or replace the production site just to preview a draft.

https://v0.app/docs/git-import

## Architecture and quality ownership

This release targets Claude Code only. No evidence establishes a universal best builder. This selection covers complementary workflows; it is not a benchmark ranking or a guarantee of output quality. Accounts, usage charges, provider limits and licenses remain separate.

## Skill discovery references

Claude Code: https://code.claude.com/docs/en/skills
This release targets Claude Code only.chatgpt.com/docs/build-skills
Install local personal skills under ~/.claude/skills and ~/.agents/skills respectively. Restart the terminal assistant after installation. For hosted sessions, use the supported account/plugin import flow or commit repository-scoped copies under .claude/skills and .agents/skills in the repository the hosted session clones. Do not assume the local machine's files are available in the cloud.
