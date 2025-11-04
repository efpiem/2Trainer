# 2Trainer

2Trainer is a microservices-based Trainer-Centric Gym Management System. This repository contains the frontend application, an Nginx API gateway, multiple backend microservices (profile, notification, billing, class), per-service PostgreSQL databases, a RabbitMQ message broker and a queue consumer, plus a small API token service.

This project was implemented as part of the "Software Development and Technologies" course at the Polytechnic Institute of Bragança by an international team of five students.

## Overview

- Frontend: React app located in `frontend/` (dev with `npm start`, build with `npm run build`).
- API Gateway: Nginx reverse proxy in `gateway/` that terminates TLS and routes traffic to backend services under path prefixes like `/profile/`, `/notification/`, `/billing/`, `/class/`.
- Microservices: `microsservices/` contains the services `profile`, `notification`, `billing`, and `class`. Each service exposes an HTTP API on its own port and uses its own PostgreSQL instance.
- Databases: Each microservice has a dedicated Postgres container and a persistent host volume under `databases/<service>/`.
- Messaging: RabbitMQ acts as the message broker; `queue/` contains a consumer (`queue_consumer.py`) that listens for `notification_email` messages and forwards them to the Notification microservice.
- API Token Service: `api_token/` implements a simple in-memory token generator/validator (Flask).

## Architecture & components

- Networks: `internal` (isolated) and `external` (accessible); most services live on the `internal` network and the gateway sits on both so it can route external traffic.
- Gateway: TLS termination, rate limiting, and path-based proxying are configured in `gateway/nginx.conf`.
- Databases: Postgres 17 containers, healthchecks with `pg_isready` and persistent storage in the `databases/` folder.
- Queue: RabbitMQ management UI is exposed on port `15672` (dev). The queue consumer currently does simple payload validation and HTTP forwarding.