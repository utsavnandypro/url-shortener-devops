3-Tier Containerized URL Shortener (url-shortener-devops)

A containerized, 3-tier URL shortener application built to demonstrate reverse proxying, private container networking, internal DNS service discovery, health-checked startup orchestration, and persistent in-memory caching using Nginx, Python (Flask), Redis, and Docker Compose.

Architecture Overview

[Client Browser]
       │  HTTP (localhost:8080)
       ▼
┌──────────────────────────────────────────────────────────┐
│  Docker Compose Private Bridge Network                   │
│                                                          │
│  ┌────────────────────┐                                  │
│  │  Nginx Proxy       │  (Exposes host port 8080 -> 80)   │
│  │  nginx:alpine      │                                  │
│  └─────────┬──────────┘                                  │
│            │  proxy_pass http://app:5000                 │
│            ▼                                             │
│  ┌────────────────────┐                                  │
│  │  Flask API Service │  (Isolated internal port 5000)   │
│  │  Python 3.11       │                                  │
│  └─────────┬──────────┘                                  │
│            │  Internal DNS: redis:6379                   │
│            ▼                                             │
│  ┌────────────────────┐      ┌────────────────────────┐  │
│  │  Redis Data Store  │─────▶│  Named Volume          │  │
│  │  redis:7-alpine    │      │  redis_data:/data      │  │
│  └────────────────────┘      └────────────────────────┘  │
└──────────────────────────────────────────────────────────┘


Key Infrastructure Highlights

Single Public Entry Point: Only the proxy (nginx:alpine) container binds to host port 8080. Both app (:5000) and redis (:6379) remain completely isolated inside Docker's private bridge network.

Header Forwarding: Nginx forwards Host $http_host and X-Real-IP $remote_addr so Flask generates accurate shortened links with the public port intact.
