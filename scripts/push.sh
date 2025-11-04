echo "=============================="
echo "==== Pushing Docker images ==="
echo "=============================="

echo $CI_REGISTRY_PASSWORD | docker login -u $CI_REGISTRY_USER --password-stdin $CI_REGISTRY

docker-compose push