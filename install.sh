#!/bin/bash
# PewPewPew Toolkit Installation Script
# This script installs the PewPewPew Cybersecurity Toolkit and its dependencies

set -e

# ANSI color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[0;33m'
NC='\033[0m' # No Color

# Print banner
echo -e "${BLUE}"
echo "    ____                 ____                 ____                 "
echo "   |  _ \ _____      __ |  _ \ _____      __ |  _ \ _____      __ "
echo "   | |_) / _ \ \ /\ / / | |_) / _ \ \ /\ / / | |_) / _ \ \ /\ / / "
echo "   |  __/  __/\ V  V /  |  __/  __/\ V  V /  |  __/  __/\ V  V /  "
echo "   |_|   \___| \_/\_/   |_|   \___| \_/\_/   |_|   \___| \_/\_/   "
echo "                                                                  "
echo -e "${NC}"
echo -e "${GREEN}Advanced Cybersecurity Toolkit Installer${NC}"
echo -e "${YELLOW}For educational and authorized security testing only${NC}"
echo ""

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo -e "${YELLOW}Warning: Running as root. It's recommended to install as a regular user.${NC}"
    read -p "Continue as root? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${RED}Installation aborted.${NC}"
        exit 1
    fi
fi

# Check system requirements
echo -e "${BLUE}Checking system requirements...${NC}"

# Check Python version
if command -v python3 &>/dev/null; then
    PYTHON_VERSION=$(python3 --version | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 8 ]; then
        echo -e "${GREEN}✓ Python $PYTHON_VERSION detected${NC}"
    else
        echo -e "${RED}✗ Python 3.8+ required, but $PYTHON_VERSION detected${NC}"
        echo -e "${YELLOW}Please install Python 3.8 or higher and try again.${NC}"
        exit 1
    fi
else
    echo -e "${RED}✗ Python 3 not found${NC}"
    echo -e "${YELLOW}Please install Python 3.8 or higher and try again.${NC}"
    exit 1
fi

# Check pip
if command -v pip3 &>/dev/null; then
    echo -e "${GREEN}✓ pip detected${NC}"
else
    echo -e "${RED}✗ pip not found${NC}"
    echo -e "${YELLOW}Installing pip...${NC}"
    if command -v apt-get &>/dev/null; then
        sudo apt-get update
        sudo apt-get install -y python3-pip
    elif command -v yum &>/dev/null; then
        sudo yum install -y python3-pip
    elif command -v brew &>/dev/null; then
        brew install python3
    else
        echo -e "${RED}✗ Could not install pip. Please install it manually.${NC}"
        exit 1
    fi
fi

# Check git
if command -v git &>/dev/null; then
    echo -e "${GREEN}✓ git detected${NC}"
else
    echo -e "${RED}✗ git not found${NC}"
    echo -e "${YELLOW}Installing git...${NC}"
    if command -v apt-get &>/dev/null; then
        sudo apt-get update
        sudo apt-get install -y git
    elif command -v yum &>/dev/null; then
        sudo yum install -y git
    elif command -v brew &>/dev/null; then
        brew install git
    else
        echo -e "${RED}✗ Could not install git. Please install it manually.${NC}"
        exit 1
    fi
fi

# Check for Docker (optional)
if command -v docker &>/dev/null; then
    echo -e "${GREEN}✓ Docker detected${NC}"
    HAS_DOCKER=true
else
    echo -e "${YELLOW}! Docker not found. Docker installation is optional but recommended.${NC}"
    HAS_DOCKER=false
fi

# Check for Java (optional)
if command -v java &>/dev/null; then
    echo -e "${GREEN}✓ Java detected${NC}"
    HAS_JAVA=true
else
    echo -e "${YELLOW}! Java not found. Some tools may not work without Java.${NC}"
    HAS_JAVA=false
fi

# Check for Node.js (optional)
if command -v node &>/dev/null; then
    echo -e "${GREEN}✓ Node.js detected${NC}"
    HAS_NODE=true
else
    echo -e "${YELLOW}! Node.js not found. Some tools may not work without Node.js.${NC}"
    HAS_NODE=false
fi

# Ask for installation method
echo ""
echo -e "${BLUE}Select installation method:${NC}"
echo "1) Standard installation (clone repository and install dependencies)"
echo "2) Docker installation (build and run in a Docker container)"
echo "3) Development installation (clone repository, create virtual environment, install dependencies)"
echo "4) Exit"
read -p "Enter your choice (1-4): " INSTALL_METHOD

case $INSTALL_METHOD in
    1)
        # Standard installation
        echo -e "${BLUE}Starting standard installation...${NC}"
        
        # Clone the repository
        echo -e "${BLUE}Cloning the repository...${NC}"
        if [ -d "pewpewpew" ]; then
            echo -e "${YELLOW}Directory 'pewpewpew' already exists.${NC}"
            read -p "Do you want to update it? (y/n) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                cd pewpewpew
                git pull
                cd ..
            fi
        else
            git clone https://github.com/th3Moo/pewpewpew.git
        fi
        
        # Install dependencies
        echo -e "${BLUE}Installing Python dependencies...${NC}"
        cd pewpewpew
        pip3 install -r requirements.txt
        
        # Compile Java files if Java is available
        if [ "$HAS_JAVA" = true ]; then
            echo -e "${BLUE}Compiling Java files...${NC}"
            if [ -f "src/exploitation/SimpleKeylogger.java" ]; then
                javac src/exploitation/SimpleKeylogger.java
            fi
        fi
        
        # Build Go files if Go is available
        if command -v go &>/dev/null; then
            echo -e "${BLUE}Building Go files...${NC}"
            if [ -f "src/network/go_network_sniffer.go" ]; then
                go build -o src/network/go_network_sniffer src/network/go_network_sniffer.go
            fi
        fi
        
        echo -e "${GREEN}Standard installation completed!${NC}"
        echo -e "${BLUE}You can now use the toolkit:${NC}"
        echo "  cd pewpewpew"
        echo "  python3 src/cli.py list"
        echo "  python3 src/gui/modern_gui.py"
        ;;
        
    2)
        # Docker installation
        if [ "$HAS_DOCKER" = false ]; then
            echo -e "${RED}Docker is not installed. Please install Docker first.${NC}"
            exit 1
        fi
        
        echo -e "${BLUE}Starting Docker installation...${NC}"
        
        # Clone the repository
        echo -e "${BLUE}Cloning the repository...${NC}"
        if [ -d "pewpewpew" ]; then
            echo -e "${YELLOW}Directory 'pewpewpew' already exists.${NC}"
            read -p "Do you want to update it? (y/n) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                cd pewpewpew
                git pull
                cd ..
            fi
        else
            git clone https://github.com/th3Moo/pewpewpew.git
        fi
        
        # Build Docker image
        echo -e "${BLUE}Building Docker image...${NC}"
        cd pewpewpew
        docker build -t pewpewpew .
        
        echo -e "${GREEN}Docker installation completed!${NC}"
        echo -e "${BLUE}You can now use the toolkit:${NC}"
        echo "  docker run -it --rm pewpewpew cli list"
        echo "  docker run -it --rm -p 5900:5900 pewpewpew gui"
        echo "  docker run -it --rm -p 8080:8080 pewpewpew api"
        ;;
        
    3)
        # Development installation
        echo -e "${BLUE}Starting development installation...${NC}"
        
        # Clone the repository
        echo -e "${BLUE}Cloning the repository...${NC}"
        if [ -d "pewpewpew" ]; then
            echo -e "${YELLOW}Directory 'pewpewpew' already exists.${NC}"
            read -p "Do you want to update it? (y/n) " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                cd pewpewpew
                git pull
                cd ..
            fi
        else
            git clone https://github.com/th3Moo/pewpewpew.git
        fi
        
        cd pewpewpew
        
        # Create virtual environment
        echo -e "${BLUE}Creating virtual environment...${NC}"
        python3 -m venv venv
        
        # Activate virtual environment
        echo -e "${BLUE}Activating virtual environment...${NC}"
        source venv/bin/activate
        
        # Install dependencies
        echo -e "${BLUE}Installing Python dependencies...${NC}"
        pip install -r requirements.txt
        
        # Install development dependencies
        echo -e "${BLUE}Installing development dependencies...${NC}"
        pip install pytest pytest-cov sphinx sphinx-rtd-theme black isort flake8
        
        # Compile Java files if Java is available
        if [ "$HAS_JAVA" = true ]; then
            echo -e "${BLUE}Compiling Java files...${NC}"
            if [ -f "src/exploitation/SimpleKeylogger.java" ]; then
                javac src/exploitation/SimpleKeylogger.java
            fi
        fi
        
        # Build Go files if Go is available
        if command -v go &>/dev/null; then
            echo -e "${BLUE}Building Go files...${NC}"
            if [ -f "src/network/go_network_sniffer.go" ]; then
                go build -o src/network/go_network_sniffer src/network/go_network_sniffer.go
            fi
        fi
        
        echo -e "${GREEN}Development installation completed!${NC}"
        echo -e "${BLUE}You can now use the toolkit:${NC}"
        echo "  cd pewpewpew"
        echo "  source venv/bin/activate"
        echo "  python src/cli.py list"
        echo "  python src/gui/modern_gui.py"
        ;;
        
    4)
        echo -e "${YELLOW}Installation aborted.${NC}"
        exit 0
        ;;
        
    *)
        echo -e "${RED}Invalid choice. Exiting.${NC}"
        exit 1
        ;;
esac

# Final instructions
echo ""
echo -e "${GREEN}Installation completed successfully!${NC}"
echo -e "${YELLOW}Remember: This toolkit is for educational and authorized security testing only.${NC}"
echo -e "${YELLOW}Always obtain proper authorization before testing any system or network.${NC}"
echo ""
echo -e "${BLUE}For more information, see the documentation in the docs/ directory.${NC}"
echo -e "${BLUE}If you encounter any issues, please report them at:${NC}"
echo -e "${BLUE}https://github.com/th3Moo/pewpewpew/issues${NC}"
echo ""
echo -e "${GREEN}Happy hacking! (ethically, of course)${NC}"