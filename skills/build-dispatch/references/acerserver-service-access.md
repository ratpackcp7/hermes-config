# acerserver Service Access Reference

## Empower (empower.cp7.dev)

- **Container**: `empower` (Docker)
- **Local access**: `docker ps | grep empower` to find port mapping
- **Non-Cloudflare direct access**: Since Bob runs on acerserver, use `docker inspect` to find the container's internal port and connect via `127.0.0.1:<port>` or the container's Docker network IP
- **Cloudflare tunnel**: `empower.cp7.dev` routes through cloudflared tunnel
- **Data**: SQLite DB at the path configured in the container (check `docker inspect empower` for volume mounts)

## General pattern for any *.cp7.dev service

1. `docker ps --format "table {{.Names}}\t{{.Ports}}" | grep <name>` — find port
2. `curl -s http://127.0.0.1:<port>/health` or `/` — direct local access
3. If container shows no ports (internal only), use `docker exec -it <name> <command>` or find the Docker network IP via `docker inspect <name> | grep IPAddress`
4. Cloudflare tunnel routes are managed in Zero Trust dashboard, not local config

## SOUL.md location

- **Filesystem**: `/home/chris/.hermes/SOUL.md` (on disk, not just system prompt)
- **Verify**: `ls -la /home/chris/.hermes/SOUL.md`
- Skills are dynamically loaded; no restart is required for repository skill edits. Runtime changes remain outside this workstream.
