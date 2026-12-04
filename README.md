# Minecraft Server Playercount Tracker

Uses packets to grab the server status, including MOTD and playercount, then stores that to a InnoDB bucket for use with grafana to visualize playercount over time, made using python sockets and hours, because bossman was present

# How to run
```uv sync```
```uv run main```