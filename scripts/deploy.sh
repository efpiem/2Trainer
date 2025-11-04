echo "=============================="
echo "=== Deploying on production =="
echo "=============================="

# SSH setup
mkdir -p ~/.ssh
echo "$SSH_PRIVATE_KEY" | tr -d '\r' > ~/.ssh/id_rsa
chmod 600 ~/.ssh/id_rsa
ssh-keyscan -H $REMOTE_SERVER >> ~/.ssh/known_hosts

# Create the remote directory
ssh $REMOTE_USER@$REMOTE_SERVER "mkdir -p $REMOTE_PATH"

# Create the api_token directory
ssh $REMOTE_USER@$REMOTE_SERVER "mkdir -p $REMOTE_PATH/api_token"

# Copy docker-compose.yml to the remote server
scp docker-compose.production.yml $REMOTE_USER@$REMOTE_SERVER:$REMOTE_PATH/docker-compose.yml

# Copy the .env file to the remote server
scp .env $REMOTE_USER@$REMOTE_SERVER:$REMOTE_PATH/.env

# Stop existing containers
ssh $REMOTE_USER@$REMOTE_SERVER "docker compose -f $REMOTE_PATH/docker-compose.yml down"
ssh $REMOTE_USER@$REMOTE_SERVER "docker rm $(docker ps -a -q)"
ssh $REMOTE_USER@$REMOTE_SERVER "service docker restart"

# Pull images and bring up containers
ssh $REMOTE_USER@$REMOTE_SERVER "docker compose -f $REMOTE_PATH/docker-compose.yml pull"
ssh $REMOTE_USER@$REMOTE_SERVER "docker compose -f $REMOTE_PATH/docker-compose.yml up -d"
