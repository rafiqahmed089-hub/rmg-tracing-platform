# Create and run the fix script
cat > ~/fix-and-deploy.sh << 'EOF'
#!/bin/bash

echo "=========================================="
echo "RMG Platform - Fix & Deploy for Low Memory"
echo "=========================================="

# Fix apt sources
echo "Fixing apt sources..."
sudo sed -i 's|http://old-releases.ubuntu.com|http://archive.ubuntu.com|g' /etc/apt/sources.list
sudo apt update --fix-missing

# Increase swap
echo "Increasing swap space..."
if [ ! -f /swapfile ]; then
    sudo fallocate -l 4G /swapfile
    sudo chmod 600 /swapfile
    sudo mkswap /swapfile
    sudo swapon /swapfile
    echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi

# Install essentials
echo "Installing essentials..."
sudo apt install -y curl wget git vim htop net-tools software-properties-common apt-transport-https ca-certificates gnupg lsb-release

# Install Docker
echo "Installing Docker..."
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
echo "Installing Docker Compose..."
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create project structure
echo "Creating project structure..."
mkdir -p ~/rmg-tracing-platform
mkdir -p ~/rmg-tracing-platform/services/{api-gateway,order-service,inventory-service,payment-service,shipping-service,trace-viewer}/static
mkdir -p ~/rmg-tracing-platform/services/shared
mkdir -p ~/rmg-tracing-platform/scripts
mkdir -p ~/rmg-tracing-platform/dashboards
mkdir -p ~/rmg-tracing-platform/logs

echo "✅ Setup complete!"
echo ""
echo "Now run: cd ~/rmg-tracing-platform && ./scripts/deploy-lowmem.sh"
EOF

# Make it executable
chmod +x ~/fix-and-deploy.sh

# RUN IT
./fix-and-deploy.sh
