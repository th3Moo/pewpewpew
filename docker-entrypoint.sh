#!/bin/bash
# Docker entrypoint script for PewPewPew Toolkit

set -e

# Create a function to start the VNC server for GUI applications
start_vnc() {
    # Start Xvfb
    Xvfb :0 -screen 0 1280x800x24 &
    
    # Start x11vnc
    x11vnc -display :0 -forever -nopw -quiet &
    
    echo "VNC server started on port 5900"
    echo "Connect with a VNC client to access the GUI"
}

# Check if we need to run the GUI
if [ "$1" = "gui" ]; then
    echo "Starting PewPewPew Toolkit GUI..."
    start_vnc
    python src/gui/modern_gui.py
    
# Check if we need to run the CLI
elif [ "$1" = "cli" ]; then
    echo "Starting PewPewPew Toolkit CLI..."
    python src/cli.py "$@"
    
# Check if we need to run a specific tool
elif [ "$1" = "tool" ]; then
    if [ -z "$2" ] || [ -z "$3" ]; then
        echo "Error: Missing category or tool name"
        echo "Usage: docker run pewpewpew tool <category> <tool_name> [args...]"
        exit 1
    fi
    
    echo "Running tool: $3 from category: $2"
    python src/cli.py run "$2" "$3" "${@:4}"
    
# Check if we need to run a shell
elif [ "$1" = "shell" ]; then
    echo "Starting shell..."
    /bin/bash
    
# Default to help if no arguments are provided
else
    echo "PewPewPew Toolkit Docker Container"
    echo ""
    echo "Usage:"
    echo "  docker run pewpewpew gui                   # Start the GUI (requires VNC client)"
    echo "  docker run pewpewpew cli [args...]         # Start the CLI with optional arguments"
    echo "  docker run pewpewpew tool <category> <tool_name> [args...]  # Run a specific tool"
    echo "  docker run pewpewpew shell                 # Start a shell"
    echo ""
    echo "Examples:"
    echo "  docker run -p 5900:5900 pewpewpew gui"
    echo "  docker run pewpewpew cli list --category network"
    echo "  docker run pewpewpew tool network network_scanner --target 192.168.1.0/24"
    echo ""
    echo "For more information, visit: https://github.com/th3Moo/pewpewpew"
fi