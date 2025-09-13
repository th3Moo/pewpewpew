#!/usr/bin/env python3
"""
PewPewPew Toolkit - API Server

This module provides a REST API for the PewPewPew toolkit, allowing remote access to toolkit functionality.
"""

import os
import sys
import json
import yaml
import logging
import importlib
import argparse
import threading
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional, Union

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Third-party imports
from fastapi import FastAPI, HTTPException, Depends, Header, Request, BackgroundTasks, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html
from pydantic import BaseModel, Field
import uvicorn
import jwt
from jwt.exceptions import InvalidTokenError
import bcrypt
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("logs/api.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("pewpewpew_api")

# Create the FastAPI app
app = FastAPI(
    title="PewPewPew Toolkit API",
    description="REST API for the PewPewPew Cybersecurity Toolkit",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
    openapi_url="/api/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load configuration
def load_config():
    """Load configuration from config file."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config", "config.yaml")
    try:
        with open(config_path, "r") as f:
            return yaml.safe_load(f)
    except Exception as e:
        logger.error(f"Error loading configuration: {e}")
        return {}

config = load_config()
api_config = config.get("api", {})

# JWT configuration
JWT_SECRET = api_config.get("authentication", {}).get("secret_key", os.urandom(32).hex())
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION = api_config.get("authentication", {}).get("token_expiry", 3600)  # seconds

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/token")

# In-memory user database (replace with a real database in production)
USERS_DB = {
    "admin": {
        "username": "admin",
        "hashed_password": bcrypt.hashpw("admin".encode(), bcrypt.gensalt()).decode(),
        "disabled": False,
        "role": "admin"
    }
}

# In-memory task database (replace with a real database in production)
TASKS_DB = {}

# Rate limiting middleware
class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute=60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_counts = {}
        self.cleanup_thread = threading.Thread(target=self._cleanup_old_requests, daemon=True)
        self.cleanup_thread.start()
    
    async def dispatch(self, request: Request, call_next):
        if not api_config.get("rate_limiting", {}).get("enabled", True):
            return await call_next(request)
        
        client_ip = request.client.host
        current_time = time.time()
        
        # Initialize or update request count for this IP
        if client_ip not in self.request_counts:
            self.request_counts[client_ip] = []
        
        # Add current request timestamp
        self.request_counts[client_ip].append(current_time)
        
        # Remove requests older than 1 minute
        self.request_counts[client_ip] = [t for t in self.request_counts[client_ip] if current_time - t < 60]
        
        # Check if rate limit is exceeded
        if len(self.request_counts[client_ip]) > self.requests_per_minute:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Please try again later."}
            )
        
        return await call_next(request)
    
    def _cleanup_old_requests(self):
        while True:
            time.sleep(60)  # Run cleanup every minute
            current_time = time.time()
            for ip in list(self.request_counts.keys()):
                self.request_counts[ip] = [t for t in self.request_counts[ip] if current_time - t < 60]
                if not self.request_counts[ip]:
                    del self.request_counts[ip]

# Add rate limiting middleware
app.add_middleware(
    RateLimitMiddleware,
    requests_per_minute=api_config.get("rate_limiting", {}).get("requests_per_minute", 60)
)

# Models
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str
    role: str
    exp: int

class User(BaseModel):
    username: str
    disabled: bool = False
    role: str = "user"

class UserInDB(User):
    hashed_password: str

class ToolRequest(BaseModel):
    category: str
    tool: str
    params: Dict[str, Any] = {}

class TaskStatus(BaseModel):
    task_id: str
    status: str
    progress: float = 0.0
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: str
    updated_at: str

class TaskCreate(BaseModel):
    category: str
    tool: str
    params: Dict[str, Any] = {}

class TaskList(BaseModel):
    tasks: List[TaskStatus]

# Authentication functions
def verify_password(plain_password, hashed_password):
    """Verify a password against a hash."""
    return bcrypt.checkpw(plain_password.encode(), hashed_password.encode())

def get_user(username: str):
    """Get a user from the database."""
    if username in USERS_DB:
        user_dict = USERS_DB[username]
        return UserInDB(**user_dict)
    return None

def authenticate_user(username: str, password: str):
    """Authenticate a user."""
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(seconds=JWT_EXPIRATION)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Get the current user from the JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role", "user")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username, role=role, exp=payload.get("exp"))
    except InvalidTokenError:
        raise credentials_exception
    user = get_user(username=token_data.username)
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)):
    """Get the current active user."""
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

# Task management functions
def create_task(category: str, tool: str, params: Dict[str, Any]) -> str:
    """Create a new task."""
    task_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    TASKS_DB[task_id] = {
        "task_id": task_id,
        "category": category,
        "tool": tool,
        "params": params,
        "status": "pending",
        "progress": 0.0,
        "result": None,
        "error": None,
        "created_at": now,
        "updated_at": now
    }
    return task_id

def get_task(task_id: str) -> Optional[Dict[str, Any]]:
    """Get a task by ID."""
    return TASKS_DB.get(task_id)

def update_task(task_id: str, **kwargs) -> bool:
    """Update a task."""
    if task_id not in TASKS_DB:
        return False
    for key, value in kwargs.items():
        if key in TASKS_DB[task_id]:
            TASKS_DB[task_id][key] = value
    TASKS_DB[task_id]["updated_at"] = datetime.utcnow().isoformat()
    return True

def list_tasks() -> List[Dict[str, Any]]:
    """List all tasks."""
    return list(TASKS_DB.values())

def run_task_in_background(task_id: str):
    """Run a task in the background."""
    task = get_task(task_id)
    if not task:
        return
    
    category = task["category"]
    tool_name = task["tool"]
    params = task["params"]
    
    try:
        # Update task status
        update_task(task_id, status="running")
        
        # Import the tool module
        module_path = f"{category}.{tool_name}"
        try:
            module = importlib.import_module(module_path)
        except ImportError:
            update_task(task_id, status="failed", error=f"Module {module_path} not found")
            return
        
        # Check if the module has a main function
        if not hasattr(module, "main"):
            update_task(task_id, status="failed", error=f"Module {module_path} has no main function")
            return
        
        # Run the tool
        try:
            result = module.main(params)
            update_task(task_id, status="completed", result=result, progress=1.0)
        except Exception as e:
            update_task(task_id, status="failed", error=str(e))
    except Exception as e:
        update_task(task_id, status="failed", error=str(e))

# API routes
@app.get("/api/docs", include_in_schema=False)
async def get_swagger_ui():
    """Get the Swagger UI."""
    return get_swagger_ui_html(
        openapi_url="/api/openapi.json",
        title="PewPewPew Toolkit API",
        oauth2_redirect_url="/api/docs/oauth2-redirect",
        swagger_js_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui-bundle.js",
        swagger_css_url="https://cdn.jsdelivr.net/npm/swagger-ui-dist@3/swagger-ui.css",
    )

@app.post("/api/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """Get an access token."""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(seconds=JWT_EXPIRATION)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/users/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """Get the current user."""
    return current_user

@app.get("/api/tools")
async def list_tools(current_user: User = Depends(get_current_active_user)):
    """List all available tools."""
    # Tool categories and their modules
    tool_categories = {
        "network": [
            {"name": "Network Scanner", "id": "network_scanner", "description": "A tool for scanning networks and identifying hosts"},
            {"name": "Advanced Network Scanner", "id": "advanced_network_scanner", "description": "An advanced network scanner with additional features"},
            {"name": "Packet Sniffer", "id": "packet_sniffer", "description": "A tool for capturing and analyzing network packets"},
            {"name": "Banner Grabber", "id": "banner_grabber", "description": "A tool for grabbing service banners from network hosts"},
            {"name": "Network Reconnaissance", "id": "network_recon", "description": "A tool for gathering information about networks"},
            {"name": "Port Scanner", "id": "port_scanner_new", "description": "A tool for scanning ports on network hosts"},
            {"name": "DNS Spoofing Tool", "id": "dns_spoofing_tool", "description": "A tool for performing DNS spoofing attacks"}
        ],
        "web": [
            {"name": "Web Vulnerability Scanner", "id": "web_vulnerability_scanner", "description": "A tool for scanning web applications for vulnerabilities"},
            {"name": "Cross-Site Scripting Tool", "id": "cross_site_scripting_tool", "description": "A tool for testing XSS vulnerabilities"},
            {"name": "XSS Exploitation Tool", "id": "xss_exploitation_tool", "description": "A tool for exploiting XSS vulnerabilities"},
            {"name": "SQL Injection Tool", "id": "sql_injection_tool", "description": "A tool for testing SQL injection vulnerabilities"},
            {"name": "Subdomain Enumerator", "id": "subdomain_enumerator", "description": "A tool for enumerating subdomains of a domain"},
            {"name": "Vulnerability Scanner", "id": "vulnerability_scanner", "description": "A general-purpose vulnerability scanner"},
            {"name": "Auth Bypass Tool", "id": "auth_bypass_header_manipulation", "description": "A tool for testing authentication bypass vulnerabilities"},
            {"name": "Paywall Bypass", "id": "paywall_bypass", "description": "A tool for bypassing paywalls"}
        ],
        "crypto": [
            {"name": "Password Cracker", "id": "password_cracker", "description": "A tool for cracking password hashes"},
            {"name": "Password Bruteforcer", "id": "password_bruteforcer", "description": "A tool for bruteforcing passwords"},
            {"name": "Advanced Wordlist Generator", "id": "advanced_wordlist_generator", "description": "A tool for generating wordlists for password cracking"},
            {"name": "Wordlist Generator", "id": "wordlist_generator", "description": "A simple wordlist generator"},
            {"name": "File Encryption Tool", "id": "file_encryption_tool", "description": "A tool for encrypting and decrypting files"},
            {"name": "Credit Card Validator/Generator", "id": "credit_card_validator_generator", "description": "A tool for validating and generating credit card numbers"}
        ],
        "forensics": [
            {"name": "Forensic Imaging Tool", "id": "forensic_imaging_tool", "description": "A tool for creating forensic images of storage devices"},
            {"name": "Anti-Forensics Tool", "id": "anti_forensics_tool", "description": "A tool for demonstrating anti-forensics techniques"},
            {"name": "File Integrity Monitor", "id": "file_integrity_monitor", "description": "A tool for monitoring file integrity"},
            {"name": "EXIF Stripper", "id": "exif_stripper", "description": "A tool for removing EXIF metadata from images"}
        ],
        "exploitation": [
            {"name": "Exploit Development Tool", "id": "exploit_development_tool", "description": "A tool for developing exploits"},
            {"name": "Custom Payload Generator", "id": "custom_payload_generation_tool", "description": "A tool for generating custom payloads"},
            {"name": "Reverse Shell", "id": "reverse_shell", "description": "A tool for creating reverse shells"},
            {"name": "Covert Backdoor", "id": "covert_backdoor", "description": "A tool for creating covert backdoors"},
            {"name": "Android ADB Exploit", "id": "android_adb_exploit", "description": "A tool for exploiting Android ADB"},
            {"name": "Privilege Escalation Tool", "id": "privilege_escalation_tool", "description": "A tool for privilege escalation"},
            {"name": "Botnet C2 Tool", "id": "botnet_c2_tool", "description": "A tool for demonstrating botnet command and control"},
            {"name": "DDoS Tool", "id": "ddos_tool", "description": "A tool for demonstrating DDoS attacks"},
            {"name": "WiFi Deauther", "id": "wifi_deauther", "description": "A tool for deauthenticating WiFi clients"},
            {"name": "Evil Twin Attack Tool", "id": "evil_twin_attack_tool", "description": "A tool for demonstrating evil twin attacks"}
        ],
        "social": [
            {"name": "Social Engineering Tool", "id": "social_engineering_tool", "description": "A tool for social engineering attacks"},
            {"name": "Phishing Attack Tool", "id": "phishing_attack_tool", "description": "A tool for phishing attacks"},
            {"name": "Phishing Kit", "id": "phishing_kit", "description": "A comprehensive phishing toolkit"},
            {"name": "Phishing Link Generator", "id": "phishing_link_generator", "description": "A tool for generating phishing links"},
            {"name": "Credential Harvester", "id": "credential_harvester", "description": "A tool for harvesting credentials"},
            {"name": "Email Spoofer", "id": "email_spoofer", "description": "A tool for spoofing email addresses"},
            {"name": "Fake Payment Page Generator", "id": "fake_payment_page_generator", "description": "A tool for generating fake payment pages"},
            {"name": "Fake KYC Generator", "id": "fake_kyc_generator", "description": "A tool for generating fake KYC documents"},
            {"name": "Malicious QR Code Generator", "id": "malicious_qr_code_generator", "description": "A tool for generating malicious QR codes"}
        ],
        "ai": [
            {"name": "AI Network Analyzer", "id": "ai_network_analyzer", "description": "An AI-powered network analyzer"},
            {"name": "AI Web Vulnerability Scanner", "id": "ai_web_vulnerability_scanner", "description": "An AI-powered web vulnerability scanner"},
            {"name": "AI Password Cracker", "id": "ai_password_cracker", "description": "An AI-powered password cracker"},
            {"name": "AI Malware Analyzer", "id": "ai_malware_analyzer", "description": "An AI-powered malware analyzer"},
            {"name": "AI Exploit Framework", "id": "ai_exploit_framework", "description": "An AI-powered exploit framework"}
        ],
        "utils": [
            {"name": "Universal Downloader", "id": "universal_downloader", "description": "A tool for downloading files from various sources"},
            {"name": "Tor Proxy Client", "id": "tor_proxy_client", "description": "A tool for routing traffic through Tor"},
            {"name": "Data Exfiltrator", "id": "data_exfiltrator", "description": "A tool for exfiltrating data"}
        ]
    }
    
    return {"categories": tool_categories}

@app.get("/api/tools/{category}/{tool}")
async def get_tool_info(
    category: str,
    tool: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get information about a specific tool."""
    try:
        # Import the tool module
        module_path = f"{category}.{tool}"
        module = importlib.import_module(module_path)
        
        # Get tool information
        info = {
            "name": tool,
            "category": category,
            "description": module.__doc__.strip() if module.__doc__ else "No description available",
            "parameters": {}
        }
        
        # Get parameters if available
        if hasattr(module, "get_parameters"):
            info["parameters"] = module.get_parameters()
        
        return info
    except ImportError:
        raise HTTPException(status_code=404, detail=f"Tool {category}/{tool} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/tasks", response_model=TaskStatus)
async def create_new_task(
    task: TaskCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user)
):
    """Create a new task."""
    task_id = create_task(task.category, task.tool, task.params)
    background_tasks.add_task(run_task_in_background, task_id)
    return get_task(task_id)

@app.get("/api/tasks", response_model=TaskList)
async def list_all_tasks(current_user: User = Depends(get_current_active_user)):
    """List all tasks."""
    return {"tasks": list_tasks()}

@app.get("/api/tasks/{task_id}", response_model=TaskStatus)
async def get_task_status(
    task_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Get the status of a task."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return task

@app.delete("/api/tasks/{task_id}")
async def delete_task(
    task_id: str,
    current_user: User = Depends(get_current_active_user)
):
    """Delete a task."""
    if task_id not in TASKS_DB:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    del TASKS_DB[task_id]
    return {"message": f"Task {task_id} deleted"}

@app.get("/api/health")
async def health_check():
    """Check the health of the API server."""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/api/version")
async def get_version():
    """Get the version of the API server."""
    return {"version": "1.0.0", "toolkit_version": "2.0.0"}

def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="PewPewPew Toolkit API Server")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8080, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    parser.add_argument("--workers", type=int, default=1, help="Number of worker processes")
    parser.add_argument("--ssl-keyfile", type=str, help="SSL key file")
    parser.add_argument("--ssl-certfile", type=str, help="SSL certificate file")
    args = parser.parse_args()
    
    # Start the server
    uvicorn.run(
        "api_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        workers=args.workers,
        ssl_keyfile=args.ssl_keyfile,
        ssl_certfile=args.ssl_certfile
    )

if __name__ == "__main__":
    main()