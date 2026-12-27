#!/usr/bin/env bash
set -Eeuo pipefail

# JobBoard isolated Oracle VPS deployment.
# Safe by design: no Docker pruning, no global service restarts, no shared DB,
# no edits to existing Nginx virtual hosts, and no firewall changes.

REPO="https://github.com/tarieciphertech/server-54-90-106-80-jobseeking-project.git"
BRANCH="main"
APP_DIR="/opt/jobboard"
DOMAIN="api.jobboard.co.zw"
COMPOSE_PROJECT="jobboard"
NGINX_SITE="/etc/nginx/sites-available/jobboard-api.conf"
NGINX_LINK="/etc/nginx/sites-enabled/jobboard-api.conf"
BOOTSTRAP_MARKER="${APP_DIR}/.admin-created"

log(){ printf '\n\033[1;36m[JobBoard]\033[0m %s\n' "$*"; }
die(){ printf '\n\033[1;31m[JobBoard ERROR]\033[0m %s\n' "$*" >&2; exit 1; }
trap 'rc=$?; printf "\n[JobBoard] Deployment stopped at line %s (exit %s). Existing services were not globally restarted.\n" "${LINENO}" "$rc" >&2; exit "$rc"' ERR

[[ $EUID -eq 0 ]] || die "Run with sudo: sudo bash deploy-jobboard.sh"
command -v docker >/dev/null || die "Docker is not installed. Install Docker first; this script will not alter your existing Docker installation."
docker compose version >/dev/null 2>&1 || die "Docker Compose plugin is unavailable."
command -v git >/dev/null || die "Git is required."
command -v nginx >/dev/null || die "Nginx is not installed. This script will not replace your web server."
command -v curl >/dev/null || die "curl is required."
command -v openssl >/dev/null || die "openssl is required."

log "Checking DNS for ${DOMAIN}"
DOMAIN_IP="$(getent ahostsv4 "$DOMAIN" | awk 'NR==1{print $1}' || true)"
[[ -n "$DOMAIN_IP" ]] || die "${DOMAIN} does not resolve yet. Point its A record to this VPS, wait for DNS propagation, then rerun."
PUBLIC_IP="$(curl -4fsS --max-time 8 https://api.ipify.org || true)"
[[ -z "$PUBLIC_IP" || "$DOMAIN_IP" == "$PUBLIC_IP" ]] || die "${DOMAIN} resolves to ${DOMAIN_IP}, but this server reports ${PUBLIC_IP}. Correct DNS before deploying."

log "Preparing isolated directory ${APP_DIR}"
if [[ -e "$APP_DIR" && ! -d "$APP_DIR/.git" ]]; then
  die "${APP_DIR} already exists and is not this Git repository. Refusing to overwrite it."
fi
if [[ ! -d "$APP_DIR/.git" ]]; then
  mkdir -p "$APP_DIR"
  git clone --branch "$BRANCH" --single-branch "$REPO" "$APP_DIR"
else
  git -C "$APP_DIR" fetch origin "$BRANCH"
  CURRENT="$(git -C "$APP_DIR" rev-parse HEAD)"
  TARGET="$(git -C "$APP_DIR" rev-parse FETCH_HEAD)"
  if [[ "$CURRENT" != "$TARGET" ]]; then
    git -C "$APP_DIR" merge --ff-only FETCH_HEAD || die "Local JobBoard checkout has changes or diverged. Resolve it manually; nothing was reset."
  fi
fi
cd "$APP_DIR"
[[ -f docker-compose.yml && -f backend/Dockerfile && -f backend/alembic.ini ]] || die "Repository deployment files are incomplete."

log "Checking ownership of port 8010"
PORT_OWNER=""
if command -v ss >/dev/null 2>&1; then
  PORT_OWNER="$(ss -ltnp 'sport = :8010' 2>/dev/null | tail -n +2 || true)"
fi
if [[ -n "$PORT_OWNER" ]]; then
  echo "$PORT_OWNER"
  # Permit the listener only when Docker confirms it is this deployment's
  # existing API service. Never stop or remove an unknown process/container.
  mapfile -t PORT_CONTAINERS < <(docker ps --filter "publish=8010" --format '{{.ID}}')
  [[ ${#PORT_CONTAINERS[@]} -eq 1 ]] || die "Port 8010 is occupied, but its owner is not one unambiguous running Docker container for this JobBoard deployment. Nothing was stopped."
  EXISTING_PROJECT="$(docker inspect --format '{{index .Config.Labels "com.docker.compose.project"}}' "${PORT_CONTAINERS[0]}")"
  EXISTING_SERVICE="$(docker inspect --format '{{index .Config.Labels "com.docker.compose.service"}}' "${PORT_CONTAINERS[0]}")"
  [[ "$EXISTING_PROJECT" == "$COMPOSE_PROJECT" && "$EXISTING_SERVICE" == "api" ]] || die "Port 8010 belongs to Docker project '${EXISTING_PROJECT:-unknown}' service '${EXISTING_SERVICE:-unknown}', not this JobBoard API. Nothing was stopped."
  log "Confirmed port 8010 belongs to the existing JobBoard API; continuing with an in-place upgrade"
fi

if [[ ! -f .env ]]; then
  log "Creating production secrets and first administrator"
  DB_PASS="$(openssl rand -hex 32)"
  JWT_PASS="$(openssl rand -hex 48)"
  read -r -p "Initial JobBoard admin email: " ADMIN_EMAIL
  [[ "$ADMIN_EMAIL" == *@*.* ]] || die "Enter a valid administrator email."
  read -r -s -p "Set initial admin password (minimum 14 characters): " ADMIN_PASSWORD
  printf '\n'
  [[ ${#ADMIN_PASSWORD} -ge 14 ]] || die "Admin password must be at least 14 characters."
  read -r -s -p "Confirm admin password: " ADMIN_PASSWORD_CONFIRM
  printf '\n'
  [[ "$ADMIN_PASSWORD" == "$ADMIN_PASSWORD_CONFIRM" ]] || die "Passwords do not match."
  umask 077
  cat > .env <<EOF
APP_NAME=JobBoard API
ENVIRONMENT=production
API_V1_PREFIX=/api/v1
DATABASE_URL=postgresql+psycopg://jobboard:${DB_PASS}@db:5432/jobboard
REDIS_URL=redis://redis:6379/0
CORS_ORIGINS=https://jobboard.co.zw
LOG_LEVEL=INFO
POSTGRES_DB=jobboard
POSTGRES_USER=jobboard
POSTGRES_PASSWORD=${DB_PASS}
JWT_SECRET=${JWT_PASS}
BOOTSTRAP_ADMIN_EMAIL=${ADMIN_EMAIL}
BOOTSTRAP_ADMIN_NAME=JobBoard Administrator
BOOTSTRAP_ADMIN_PASSWORD=${ADMIN_PASSWORD}
EOF
  unset DB_PASS JWT_PASS ADMIN_PASSWORD ADMIN_PASSWORD_CONFIRM
  chmod 600 .env
else
  log "Using existing protected .env; secrets will not be overwritten"
  chmod 600 .env
fi

log "Starting only this project's database and Redis"
docker compose -p "$COMPOSE_PROJECT" up -d db redis
log "Building JobBoard containers"
docker compose -p "$COMPOSE_PROJECT" build
log "Applying database migrations"
docker compose -p "$COMPOSE_PROJECT" run --rm api alembic -c alembic.ini upgrade head

if [[ ! -f "$BOOTSTRAP_MARKER" ]]; then
  log "Creating initial administrator"
  docker compose -p "$COMPOSE_PROJECT" run --rm api python -m scripts.create_admin
  touch "$BOOTSTRAP_MARKER"
  chmod 600 "$BOOTSTRAP_MARKER"
  # Remove bootstrap password from the environment file after one-time use.
  sed -i '/^BOOTSTRAP_ADMIN_PASSWORD=/d' .env
fi

log "Starting JobBoard API, worker and scheduler"
docker compose -p "$COMPOSE_PROJECT" up -d

log "Checking API readiness"
READY=0
for attempt in $(seq 1 30); do
  if curl -fsS --max-time 3 http://127.0.0.1:8010/health/ready >/tmp/jobboard-ready.json; then
    READY=1
    break
  fi
  sleep 2
done
[[ "$READY" -eq 1 ]] || {
  docker compose -p "$COMPOSE_PROJECT" logs --tail=80 api db redis
  die "API did not become ready. Review the JobBoard logs above."
}
cat /tmp/jobboard-ready.json
rm -f /tmp/jobboard-ready.json

# Never overwrite an existing Nginx site file.
if [[ -e "$NGINX_SITE" && ! -L "$NGINX_LINK" ]]; then
  die "${NGINX_SITE} already exists. Refusing to overwrite an existing Nginx configuration."
fi
if [[ ! -e "$NGINX_SITE" ]]; then
  log "Installing a dedicated HTTP-only Nginx site"
  cat > "$NGINX_SITE" <<'NGINX'
server {
    listen 80;
    server_name api.jobboard.co.zw;
    location /.well-known/acme-challenge/ { root /var/www/html; }
    location / {
        proxy_pass http://127.0.0.1:8010;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_connect_timeout 10s;
        proxy_read_timeout 30s;
        client_max_body_size 2m;
    }
}
NGINX
fi
if [[ ! -L "$NGINX_LINK" ]]; then
  ln -s "$NGINX_SITE" "$NGINX_LINK"
fi
nginx -t
systemctl reload nginx

if [[ ! -s "/etc/letsencrypt/live/${DOMAIN}/fullchain.pem" ]]; then
  log "Obtaining HTTPS certificate for ${DOMAIN}"
  if ! command -v certbot >/dev/null; then
    command -v apt-get >/dev/null || die "Certbot is missing and this OS has no apt-get. Install certbot with the Nginx plugin, then rerun."
    apt-get update
    DEBIAN_FRONTEND=noninteractive apt-get install -y certbot python3-certbot-nginx
  fi
  CERT_EMAIL="$(sed -n 's/^BOOTSTRAP_ADMIN_EMAIL=//p' .env | tail -n 1)"
  [[ "$CERT_EMAIL" == *@*.* ]] || die "A valid BOOTSTRAP_ADMIN_EMAIL is required in .env to register the TLS certificate."
  certbot --nginx --non-interactive --agree-tos --email "$CERT_EMAIL" -d "$DOMAIN" --redirect
else
  log "Existing TLS certificate found; keeping it"
fi

log "Final HTTPS health check"
curl -fsS --max-time 10 "https://${DOMAIN}/health/ready"
printf '\n\033[1;32mJobBoard API deployment completed.\033[0m\n'
printf 'API: https://%s\n' "$DOMAIN"
printf 'Health: https://%s/health/ready\n' "$DOMAIN"
printf 'Admin portal: https://jobboard.co.zw/#/admin\n'
printf 'Compose project: %s (isolated)\n' "$COMPOSE_PROJECT"
