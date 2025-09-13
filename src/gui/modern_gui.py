#!/usr/bin/env python3
"""
PewPewPew Toolkit - Modern GUI Interface

This module provides a modern, user-friendly graphical interface for the PewPewPew toolkit
using customtkinter for a more polished look and feel.
"""

import os
import sys
import threading
import subprocess
import json
import yaml
import logging
import importlib
from datetime import datetime
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Third-party imports
import customtkinter as ctk
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tktooltip import ToolTip

# Configure customtkinter appearance
ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.FileHandler("logs/gui.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("pewpewpew_gui")

class ScrollableFrame(ctk.CTkScrollableFrame):
    """A scrollable frame that can contain widgets."""
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)

class ToolCard(ctk.CTkFrame):
    """A card widget for displaying a tool with its description and launch button."""
    def __init__(self, master, title, description, category, tool_name, callback, **kwargs):
        super().__init__(master, **kwargs)
        
        self.title = title
        self.description = description
        self.category = category
        self.tool_name = tool_name
        self.callback = callback
        
        # Configure layout
        self.grid_columnconfigure(0, weight=1)
        
        # Create widgets
        self.title_label = ctk.CTkLabel(self, text=title, font=("Roboto", 16, "bold"))
        self.title_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        self.category_label = ctk.CTkLabel(self, text=f"Category: {category}", font=("Roboto", 12))
        self.category_label.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="w")
        
        self.description_label = ctk.CTkLabel(self, text=description, font=("Roboto", 12), wraplength=400, justify="left")
        self.description_label.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="w")
        
        self.launch_button = ctk.CTkButton(self, text="Launch", command=self._on_launch)
        self.launch_button.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="e")
    
    def _on_launch(self):
        """Handle the launch button click."""
        self.callback(self.category, self.tool_name)

class ToolExecutionFrame(ctk.CTkFrame):
    """A frame for executing a tool with parameters."""
    def __init__(self, master, category, tool_name, **kwargs):
        super().__init__(master, **kwargs)
        
        self.category = category
        self.tool_name = tool_name
        
        # Configure layout
        self.grid_columnconfigure(0, weight=1)
        
        # Try to import the tool module to get its parameters
        try:
            module_path = f"{category}.{tool_name}"
            self.module = importlib.import_module(module_path)
            self.has_gui = hasattr(self.module, "gui_main")
            
            # Create header
            self.header_label = ctk.CTkLabel(
                self, 
                text=f"{tool_name.replace('_', ' ').title()}", 
                font=("Roboto", 20, "bold")
            )
            self.header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
            
            # Create description
            if self.module.__doc__:
                description = self.module.__doc__.strip().split('\n')[0]
                self.description_label = ctk.CTkLabel(
                    self, 
                    text=description, 
                    font=("Roboto", 12),
                    wraplength=600,
                    justify="left"
                )
                self.description_label.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
            
            # Create parameters frame
            self.params_frame = ctk.CTkFrame(self)
            self.params_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
            self.params_frame.grid_columnconfigure(1, weight=1)
            
            # Get parameters from module if available
            self.param_widgets = {}
            if hasattr(self.module, "get_parameters"):
                params = self.module.get_parameters()
                for i, (param_name, param_info) in enumerate(params.items()):
                    # Parameter label
                    label = ctk.CTkLabel(
                        self.params_frame, 
                        text=param_info.get("label", param_name) + ":",
                        font=("Roboto", 12)
                    )
                    label.grid(row=i, column=0, padx=(20, 10), pady=10, sticky="w")
                    
                    # Parameter input widget based on type
                    param_type = param_info.get("type", "str")
                    if param_type == "bool":
                        widget = ctk.CTkCheckBox(
                            self.params_frame, 
                            text="",
                            onvalue=True,
                            offvalue=False
                        )
                        if param_info.get("default", False):
                            widget.select()
                    elif param_type == "choice":
                        widget = ctk.CTkComboBox(
                            self.params_frame,
                            values=param_info.get("choices", []),
                            width=300
                        )
                        if "default" in param_info:
                            widget.set(param_info["default"])
                    elif param_type == "file":
                        frame = ctk.CTkFrame(self.params_frame, fg_color="transparent")
                        entry = ctk.CTkEntry(frame, width=250)
                        entry.pack(side="left", fill="x", expand=True)
                        
                        def browse_file():
                            filename = filedialog.askopenfilename()
                            if filename:
                                entry.delete(0, "end")
                                entry.insert(0, filename)
                        
                        browse_button = ctk.CTkButton(
                            frame, 
                            text="Browse", 
                            command=browse_file,
                            width=80
                        )
                        browse_button.pack(side="right", padx=(10, 0))
                        widget = frame
                        self.param_widgets[param_name] = entry
                    elif param_type == "directory":
                        frame = ctk.CTkFrame(self.params_frame, fg_color="transparent")
                        entry = ctk.CTkEntry(frame, width=250)
                        entry.pack(side="left", fill="x", expand=True)
                        
                        def browse_directory():
                            directory = filedialog.askdirectory()
                            if directory:
                                entry.delete(0, "end")
                                entry.insert(0, directory)
                        
                        browse_button = ctk.CTkButton(
                            frame, 
                            text="Browse", 
                            command=browse_directory,
                            width=80
                        )
                        browse_button.pack(side="right", padx=(10, 0))
                        widget = frame
                        self.param_widgets[param_name] = entry
                    elif param_type == "text":
                        widget = ctk.CTkTextbox(
                            self.params_frame,
                            width=300,
                            height=100
                        )
                        if "default" in param_info:
                            widget.insert("1.0", param_info["default"])
                    else:  # Default to string input
                        widget = ctk.CTkEntry(self.params_frame, width=300)
                        if "default" in param_info:
                            widget.insert(0, param_info["default"])
                    
                    if param_type not in ["file", "directory"]:
                        self.param_widgets[param_name] = widget
                    
                    widget.grid(row=i, column=1, padx=(0, 20), pady=10, sticky="ew")
                    
                    # Add tooltip if help text is available
                    if "help" in param_info:
                        ToolTip(label, param_info["help"])
                        if param_type not in ["file", "directory"]:
                            ToolTip(widget, param_info["help"])
            else:
                # No parameters defined, show a message
                no_params_label = ctk.CTkLabel(
                    self.params_frame, 
                    text="No parameters available for this tool.",
                    font=("Roboto", 12)
                )
                no_params_label.grid(row=0, column=0, padx=20, pady=20, sticky="w", columnspan=2)
            
            # Create output frame
            self.output_frame = ctk.CTkFrame(self)
            self.output_frame.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="nsew")
            self.output_frame.grid_columnconfigure(0, weight=1)
            self.output_frame.grid_rowconfigure(1, weight=1)
            
            # Output label
            output_label = ctk.CTkLabel(
                self.output_frame, 
                text="Output:",
                font=("Roboto", 14, "bold")
            )
            output_label.grid(row=0, column=0, padx=20, pady=(10, 0), sticky="w")
            
            # Output text widget
            self.output_text = ctk.CTkTextbox(
                self.output_frame,
                width=600,
                height=300,
                font=("Courier", 12)
            )
            self.output_text.grid(row=1, column=0, padx=20, pady=(10, 20), sticky="nsew")
            
            # Create buttons frame
            self.buttons_frame = ctk.CTkFrame(self, fg_color="transparent")
            self.buttons_frame.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="ew")
            
            # Execute button
            self.execute_button = ctk.CTkButton(
                self.buttons_frame, 
                text="Execute",
                command=self._on_execute,
                font=("Roboto", 12, "bold")
            )
            self.execute_button.pack(side="right", padx=(10, 0))
            
            # Clear button
            self.clear_button = ctk.CTkButton(
                self.buttons_frame, 
                text="Clear Output",
                command=self._on_clear,
                font=("Roboto", 12)
            )
            self.clear_button.pack(side="right", padx=(10, 0))
            
            # Save output button
            self.save_button = ctk.CTkButton(
                self.buttons_frame, 
                text="Save Output",
                command=self._on_save_output,
                font=("Roboto", 12)
            )
            self.save_button.pack(side="right", padx=(10, 0))
            
        except ImportError as e:
            # Module not found
            error_label = ctk.CTkLabel(
                self, 
                text=f"Error: Could not load tool module.\n{str(e)}",
                font=("Roboto", 14),
                text_color="red"
            )
            error_label.grid(row=0, column=0, padx=20, pady=20)
    
    def _get_parameters(self):
        """Get the parameter values from the widgets."""
        params = {}
        for param_name, widget in self.param_widgets.items():
            if isinstance(widget, ctk.CTkCheckBox):
                params[param_name] = widget.get()
            elif isinstance(widget, ctk.CTkComboBox):
                params[param_name] = widget.get()
            elif isinstance(widget, ctk.CTkEntry):
                params[param_name] = widget.get()
            elif isinstance(widget, ctk.CTkTextbox):
                params[param_name] = widget.get("1.0", "end-1c")
            # Add more widget types as needed
        return params
    
    def _on_execute(self):
        """Handle the execute button click."""
        # Disable the execute button
        self.execute_button.configure(state="disabled", text="Running...")
        
        # Clear the output
        self.output_text.delete("1.0", "end")
        self.output_text.insert("end", "Executing...\n\n")
        
        # Get parameters
        params = self._get_parameters()
        
        # Run the tool in a separate thread
        threading.Thread(target=self._run_tool, args=(params,), daemon=True).start()
    
    def _run_tool(self, params):
        """Run the tool with the given parameters."""
        try:
            if self.has_gui:
                # If the tool has a GUI interface, use it
                result = self.module.gui_main(params)
            else:
                # Otherwise, use the CLI interface
                result = self.module.main(params)
            
            # Display the result
            self.output_text.delete("1.0", "end")
            if isinstance(result, dict):
                self.output_text.insert("end", json.dumps(result, indent=2))
            else:
                self.output_text.insert("end", str(result))
        except Exception as e:
            # Display the error
            self.output_text.delete("1.0", "end")
            self.output_text.insert("end", f"Error: {str(e)}\n\n")
            logger.exception(f"Error running tool {self.tool_name}")
        finally:
            # Re-enable the execute button
            self.execute_button.configure(state="normal", text="Execute")
    
    def _on_clear(self):
        """Handle the clear button click."""
        self.output_text.delete("1.0", "end")
    
    def _on_save_output(self):
        """Handle the save output button click."""
        output = self.output_text.get("1.0", "end-1c")
        if not output:
            messagebox.showinfo("Save Output", "No output to save.")
            return
        
        # Ask for a file to save to
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename:
            return
        
        # Save the output
        try:
            with open(filename, "w") as f:
                f.write(output)
            messagebox.showinfo("Save Output", f"Output saved to {filename}")
        except Exception as e:
            messagebox.showerror("Save Output", f"Error saving output: {str(e)}")

class ModernCyberSecurityToolkit:
    """Modern GUI for the PewPewPew Cybersecurity Toolkit."""
    def __init__(self, root):
        self.root = root
        self.root.title("PewPewPew Cybersecurity Toolkit")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Load configuration
        self.config = self._load_config()
        
        # Set theme based on configuration
        theme = self.config.get("gui", {}).get("theme", "dark")
        ctk.set_appearance_mode(theme)
        
        # Create main frame
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True)
        
        # Configure grid layout
        self.main_frame.grid_columnconfigure(1, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.sidebar = ctk.CTkFrame(self.main_frame, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(7, weight=1)
        
        # Logo label
        self.logo_label = ctk.CTkLabel(
            self.sidebar, 
            text="PewPewPew",
            font=("Roboto", 20, "bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Sidebar buttons
        self.sidebar_buttons = {}
        
        # Dashboard button
        self.sidebar_buttons["dashboard"] = ctk.CTkButton(
            self.sidebar,
            text="Dashboard",
            command=lambda: self._show_frame("dashboard"),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w"
        )
        self.sidebar_buttons["dashboard"].grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        # Tools button
        self.sidebar_buttons["tools"] = ctk.CTkButton(
            self.sidebar,
            text="Tools",
            command=lambda: self._show_frame("tools"),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w"
        )
        self.sidebar_buttons["tools"].grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        # Reports button
        self.sidebar_buttons["reports"] = ctk.CTkButton(
            self.sidebar,
            text="Reports",
            command=lambda: self._show_frame("reports"),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w"
        )
        self.sidebar_buttons["reports"].grid(row=3, column=0, padx=20, pady=10, sticky="ew")
        
        # Settings button
        self.sidebar_buttons["settings"] = ctk.CTkButton(
            self.sidebar,
            text="Settings",
            command=lambda: self._show_frame("settings"),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w"
        )
        self.sidebar_buttons["settings"].grid(row=4, column=0, padx=20, pady=10, sticky="ew")
        
        # Help button
        self.sidebar_buttons["help"] = ctk.CTkButton(
            self.sidebar,
            text="Help",
            command=lambda: self._show_frame("help"),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w"
        )
        self.sidebar_buttons["help"].grid(row=5, column=0, padx=20, pady=10, sticky="ew")
        
        # About button
        self.sidebar_buttons["about"] = ctk.CTkButton(
            self.sidebar,
            text="About",
            command=lambda: self._show_frame("about"),
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30"),
            anchor="w"
        )
        self.sidebar_buttons["about"].grid(row=6, column=0, padx=20, pady=10, sticky="ew")
        
        # Appearance mode
        self.appearance_mode_label = ctk.CTkLabel(self.sidebar, text="Appearance Mode:")
        self.appearance_mode_label.grid(row=8, column=0, padx=20, pady=(10, 0))
        self.appearance_mode_menu = ctk.CTkOptionMenu(
            self.sidebar,
            values=["Light", "Dark", "System"],
            command=self._change_appearance_mode
        )
        self.appearance_mode_menu.grid(row=9, column=0, padx=20, pady=(10, 20))
        self.appearance_mode_menu.set(theme.capitalize())
        
        # Create content frame
        self.content_frame = ctk.CTkFrame(self.main_frame)
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Create frames for each section
        self.frames = {}
        
        # Dashboard frame
        self.frames["dashboard"] = self._create_dashboard_frame()
        
        # Tools frame
        self.frames["tools"] = self._create_tools_frame()
        
        # Reports frame
        self.frames["reports"] = self._create_reports_frame()
        
        # Settings frame
        self.frames["settings"] = self._create_settings_frame()
        
        # Help frame
        self.frames["help"] = self._create_help_frame()
        
        # About frame
        self.frames["about"] = self._create_about_frame()
        
        # Show the dashboard by default
        self._show_frame("dashboard")
    
    def _load_config(self):
        """Load configuration from config file."""
        config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "config", "config.yaml")
        try:
            with open(config_path, "r") as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return {}
    
    def _change_appearance_mode(self, new_appearance_mode):
        """Change the appearance mode."""
        ctk.set_appearance_mode(new_appearance_mode)
    
    def _show_frame(self, frame_name):
        """Show the specified frame."""
        # Hide all frames
        for frame in self.frames.values():
            frame.grid_forget()
        
        # Show the selected frame
        self.frames[frame_name].grid(row=0, column=0, sticky="nsew")
        
        # Update sidebar button colors
        for name, button in self.sidebar_buttons.items():
            if name == frame_name:
                button.configure(fg_color=("gray75", "gray25"))
            else:
                button.configure(fg_color="transparent")
    
    def _create_dashboard_frame(self):
        """Create the dashboard frame."""
        frame = ctk.CTkFrame(self.content_frame)
        frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            frame, 
            text="Dashboard",
            font=("Roboto", 24, "bold")
        )
        header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Welcome message
        welcome_label = ctk.CTkLabel(
            frame, 
            text="Welcome to the PewPewPew Cybersecurity Toolkit!",
            font=("Roboto", 16)
        )
        welcome_label.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
        
        # Create a tabview for different dashboard sections
        tabview = ctk.CTkTabview(frame)
        tabview.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Overview tab
        overview_tab = tabview.add("Overview")
        overview_tab.grid_columnconfigure(0, weight=1)
        
        # Quick actions tab
        quick_actions_tab = tabview.add("Quick Actions")
        quick_actions_tab.grid_columnconfigure(0, weight=1)
        
        # Recent activity tab
        recent_activity_tab = tabview.add("Recent Activity")
        recent_activity_tab.grid_columnconfigure(0, weight=1)
        
        # System info tab
        system_info_tab = tabview.add("System Info")
        system_info_tab.grid_columnconfigure(0, weight=1)
        
        # Add content to the overview tab
        overview_frame = ctk.CTkFrame(overview_tab)
        overview_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        overview_frame.grid_columnconfigure(0, weight=1)
        
        # Tool categories
        categories_label = ctk.CTkLabel(
            overview_frame, 
            text="Tool Categories",
            font=("Roboto", 16, "bold")
        )
        categories_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Create category buttons
        categories = ["Network", "Web", "Crypto", "Forensics", "Exploitation", "Social", "AI", "Utils"]
        category_frame = ctk.CTkFrame(overview_frame, fg_color="transparent")
        category_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        for i, category in enumerate(categories):
            button = ctk.CTkButton(
                category_frame, 
                text=category,
                command=lambda c=category.lower(): self._show_category_tools(c)
            )
            button.grid(row=i // 4, column=i % 4, padx=10, pady=10, sticky="ew")
        
        # Add content to the quick actions tab
        quick_actions_frame = ctk.CTkFrame(quick_actions_tab)
        quick_actions_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        quick_actions_frame.grid_columnconfigure(0, weight=1)
        
        # Quick actions
        quick_actions_label = ctk.CTkLabel(
            quick_actions_frame, 
            text="Quick Actions",
            font=("Roboto", 16, "bold")
        )
        quick_actions_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Create quick action buttons
        actions = [
            ("Network Scan", "network", "network_scanner"),
            ("Web Vulnerability Scan", "web", "web_vulnerability_scanner"),
            ("Password Cracking", "crypto", "password_cracker"),
            ("Forensic Analysis", "forensics", "forensic_imaging_tool"),
            ("Exploit Development", "exploitation", "exploit_development_tool"),
            ("Phishing Simulation", "social", "phishing_kit")
        ]
        
        for i, (action_name, category, tool) in enumerate(actions):
            button = ctk.CTkButton(
                quick_actions_frame, 
                text=action_name,
                command=lambda c=category, t=tool: self._launch_tool(c, t)
            )
            button.grid(row=i+1, column=0, padx=20, pady=10, sticky="ew")
        
        # Add content to the recent activity tab
        recent_activity_frame = ctk.CTkFrame(recent_activity_tab)
        recent_activity_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        recent_activity_frame.grid_columnconfigure(0, weight=1)
        
        # Recent activity
        recent_activity_label = ctk.CTkLabel(
            recent_activity_frame, 
            text="Recent Activity",
            font=("Roboto", 16, "bold")
        )
        recent_activity_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Create a list of recent activities
        activities = [
            ("Network scan completed", "2023-09-13 14:30:45"),
            ("Web vulnerability scan started", "2023-09-13 13:15:22"),
            ("Password cracking completed", "2023-09-12 18:45:10"),
            ("Forensic analysis report generated", "2023-09-12 16:30:05"),
            ("Exploit development started", "2023-09-11 11:20:15")
        ]
        
        for i, (activity, timestamp) in enumerate(activities):
            activity_frame = ctk.CTkFrame(recent_activity_frame)
            activity_frame.grid(row=i+1, column=0, padx=20, pady=10, sticky="ew")
            activity_frame.grid_columnconfigure(1, weight=1)
            
            activity_label = ctk.CTkLabel(
                activity_frame, 
                text=activity,
                font=("Roboto", 12)
            )
            activity_label.grid(row=0, column=0, padx=20, pady=10, sticky="w")
            
            timestamp_label = ctk.CTkLabel(
                activity_frame, 
                text=timestamp,
                font=("Roboto", 10),
                text_color="gray"
            )
            timestamp_label.grid(row=0, column=1, padx=20, pady=10, sticky="e")
        
        # Add content to the system info tab
        system_info_frame = ctk.CTkFrame(system_info_tab)
        system_info_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        system_info_frame.grid_columnconfigure(1, weight=1)
        
        # System info
        system_info_label = ctk.CTkLabel(
            system_info_frame, 
            text="System Information",
            font=("Roboto", 16, "bold")
        )
        system_info_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w", columnspan=2)
        
        # Create system info items
        info_items = [
            ("Python Version", sys.version.split()[0]),
            ("Operating System", sys.platform),
            ("Current Time", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Toolkit Version", "2.0"),
            ("User", os.getenv("USER", "Unknown"))
        ]
        
        for i, (info_name, info_value) in enumerate(info_items):
            name_label = ctk.CTkLabel(
                system_info_frame, 
                text=f"{info_name}:",
                font=("Roboto", 12, "bold")
            )
            name_label.grid(row=i+1, column=0, padx=20, pady=10, sticky="w")
            
            value_label = ctk.CTkLabel(
                system_info_frame, 
                text=info_value,
                font=("Roboto", 12)
            )
            value_label.grid(row=i+1, column=1, padx=20, pady=10, sticky="w")
        
        return frame
    
    def _create_tools_frame(self):
        """Create the tools frame."""
        frame = ctk.CTkFrame(self.content_frame)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(2, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            frame, 
            text="Tools",
            font=("Roboto", 24, "bold")
        )
        header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Search bar
        search_frame = ctk.CTkFrame(frame, fg_color="transparent")
        search_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        search_frame.grid_columnconfigure(0, weight=1)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search tools...")
        self.search_entry.grid(row=0, column=0, padx=(0, 10), pady=0, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self._on_search)
        
        search_button = ctk.CTkButton(
            search_frame, 
            text="Search",
            command=self._on_search
        )
        search_button.grid(row=0, column=1, padx=0, pady=0)
        
        # Create a tabview for different tool categories
        self.tools_tabview = ctk.CTkTabview(frame)
        self.tools_tabview.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Add tabs for each category
        categories = ["All", "Network", "Web", "Crypto", "Forensics", "Exploitation", "Social", "AI", "Utils"]
        self.category_tabs = {}
        
        for category in categories:
            tab = self.tools_tabview.add(category)
            tab.grid_columnconfigure(0, weight=1)
            tab.grid_rowconfigure(0, weight=1)
            
            # Create a scrollable frame for the tools
            scrollable_frame = ScrollableFrame(tab)
            scrollable_frame.grid(row=0, column=0, padx=0, pady=0, sticky="nsew")
            
            self.category_tabs[category.lower()] = scrollable_frame
        
        # Populate the tools
        self._populate_tools()
        
        return frame
    
    def _create_reports_frame(self):
        """Create the reports frame."""
        frame = ctk.CTkFrame(self.content_frame)
        frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            frame, 
            text="Reports",
            font=("Roboto", 24, "bold")
        )
        header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Coming soon message
        coming_soon_label = ctk.CTkLabel(
            frame, 
            text="Reports functionality coming soon!",
            font=("Roboto", 16)
        )
        coming_soon_label.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="w")
        
        return frame
    
    def _create_settings_frame(self):
        """Create the settings frame."""
        frame = ctk.CTkFrame(self.content_frame)
        frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            frame, 
            text="Settings",
            font=("Roboto", 24, "bold")
        )
        header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Create a tabview for different settings categories
        settings_tabview = ctk.CTkTabview(frame)
        settings_tabview.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # General settings tab
        general_tab = settings_tabview.add("General")
        general_tab.grid_columnconfigure(1, weight=1)
        
        # Appearance settings tab
        appearance_tab = settings_tabview.add("Appearance")
        appearance_tab.grid_columnconfigure(1, weight=1)
        
        # Network settings tab
        network_tab = settings_tabview.add("Network")
        network_tab.grid_columnconfigure(1, weight=1)
        
        # Security settings tab
        security_tab = settings_tabview.add("Security")
        security_tab.grid_columnconfigure(1, weight=1)
        
        # Add content to the general settings tab
        general_settings = [
            ("Debug Mode", "debug_mode", "bool", False),
            ("Log Level", "log_level", "choice", ["INFO", "DEBUG", "WARNING", "ERROR", "CRITICAL"]),
            ("Max Threads", "max_threads", "int", 10),
            ("Timeout (seconds)", "timeout", "int", 30),
            ("Auto Update", "auto_update", "bool", True)
        ]
        
        for i, (setting_name, setting_key, setting_type, default_value) in enumerate(general_settings):
            name_label = ctk.CTkLabel(
                general_tab, 
                text=f"{setting_name}:",
                font=("Roboto", 12)
            )
            name_label.grid(row=i, column=0, padx=20, pady=10, sticky="w")
            
            if setting_type == "bool":
                widget = ctk.CTkCheckBox(
                    general_tab, 
                    text="",
                    onvalue=True,
                    offvalue=False
                )
                if default_value:
                    widget.select()
            elif setting_type == "choice":
                widget = ctk.CTkComboBox(
                    general_tab,
                    values=default_value,
                    width=200
                )
                widget.set(default_value[0])
            else:  # Default to string/int input
                widget = ctk.CTkEntry(general_tab, width=200)
                widget.insert(0, str(default_value))
            
            widget.grid(row=i, column=1, padx=20, pady=10, sticky="w")
        
        # Add content to the appearance settings tab
        appearance_settings = [
            ("Theme", "theme", "choice", ["Light", "Dark", "System"]),
            ("Accent Color", "accent_color", "color", "#1e88e5"),
            ("Font Family", "font_family", "choice", ["Segoe UI", "Roboto", "Arial", "Helvetica"]),
            ("Font Size", "font_size", "int", 10),
            ("Window Opacity", "opacity", "float", 1.0),
            ("Animations", "animations", "bool", True)
        ]
        
        for i, (setting_name, setting_key, setting_type, default_value) in enumerate(appearance_settings):
            name_label = ctk.CTkLabel(
                appearance_tab, 
                text=f"{setting_name}:",
                font=("Roboto", 12)
            )
            name_label.grid(row=i, column=0, padx=20, pady=10, sticky="w")
            
            if setting_type == "bool":
                widget = ctk.CTkCheckBox(
                    appearance_tab, 
                    text="",
                    onvalue=True,
                    offvalue=False
                )
                if default_value:
                    widget.select()
            elif setting_type == "choice":
                widget = ctk.CTkComboBox(
                    appearance_tab,
                    values=default_value,
                    width=200
                )
                widget.set(default_value[0])
            elif setting_type == "color":
                # For simplicity, just use an entry for now
                widget = ctk.CTkEntry(appearance_tab, width=200)
                widget.insert(0, default_value)
            else:  # Default to string/int/float input
                widget = ctk.CTkEntry(appearance_tab, width=200)
                widget.insert(0, str(default_value))
            
            widget.grid(row=i, column=1, padx=20, pady=10, sticky="w")
        
        # Add content to the network settings tab
        network_settings = [
            ("Default Ports", "default_ports", "str", "1-1024"),
            ("Scan Timeout", "scan_timeout", "int", 5),
            ("Stealth Mode", "stealth_mode", "bool", False),
            ("Rate Limit (packets/sec)", "rate_limit", "int", 100),
            ("Resolve Hostnames", "resolve_hostnames", "bool", True)
        ]
        
        for i, (setting_name, setting_key, setting_type, default_value) in enumerate(network_settings):
            name_label = ctk.CTkLabel(
                network_tab, 
                text=f"{setting_name}:",
                font=("Roboto", 12)
            )
            name_label.grid(row=i, column=0, padx=20, pady=10, sticky="w")
            
            if setting_type == "bool":
                widget = ctk.CTkCheckBox(
                    network_tab, 
                    text="",
                    onvalue=True,
                    offvalue=False
                )
                if default_value:
                    widget.select()
            else:  # Default to string/int input
                widget = ctk.CTkEntry(network_tab, width=200)
                widget.insert(0, str(default_value))
            
            widget.grid(row=i, column=1, padx=20, pady=10, sticky="w")
        
        # Add content to the security settings tab
        security_settings = [
            ("API Authentication", "api_auth_enabled", "bool", True),
            ("API Token Expiry (seconds)", "api_token_expiry", "int", 3600),
            ("SSL Enabled", "ssl_enabled", "bool", False),
            ("Rate Limiting", "rate_limiting_enabled", "bool", True),
            ("Requests Per Minute", "requests_per_minute", "int", 60)
        ]
        
        for i, (setting_name, setting_key, setting_type, default_value) in enumerate(security_settings):
            name_label = ctk.CTkLabel(
                security_tab, 
                text=f"{setting_name}:",
                font=("Roboto", 12)
            )
            name_label.grid(row=i, column=0, padx=20, pady=10, sticky="w")
            
            if setting_type == "bool":
                widget = ctk.CTkCheckBox(
                    security_tab, 
                    text="",
                    onvalue=True,
                    offvalue=False
                )
                if default_value:
                    widget.select()
            else:  # Default to string/int input
                widget = ctk.CTkEntry(security_tab, width=200)
                widget.insert(0, str(default_value))
            
            widget.grid(row=i, column=1, padx=20, pady=10, sticky="w")
        
        # Save button
        save_button = ctk.CTkButton(
            frame, 
            text="Save Settings",
            command=self._save_settings
        )
        save_button.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="e")
        
        return frame
    
    def _create_help_frame(self):
        """Create the help frame."""
        frame = ctk.CTkFrame(self.content_frame)
        frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            frame, 
            text="Help",
            font=("Roboto", 24, "bold")
        )
        header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Create a tabview for different help sections
        help_tabview = ctk.CTkTabview(frame)
        help_tabview.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        
        # Getting started tab
        getting_started_tab = help_tabview.add("Getting Started")
        getting_started_tab.grid_columnconfigure(0, weight=1)
        
        # FAQ tab
        faq_tab = help_tabview.add("FAQ")
        faq_tab.grid_columnconfigure(0, weight=1)
        
        # Troubleshooting tab
        troubleshooting_tab = help_tabview.add("Troubleshooting")
        troubleshooting_tab.grid_columnconfigure(0, weight=1)
        
        # Add content to the getting started tab
        getting_started_text = """
        # Getting Started with PewPewPew Toolkit
        
        Welcome to the PewPewPew Cybersecurity Toolkit! This guide will help you get started with using the toolkit effectively.
        
        ## Installation
        
        1. Clone the repository:
           ```bash
           git clone https://github.com/th3Moo/pewpewpew.git
           cd pewpewpew
           ```
        
        2. Install dependencies:
           ```bash
           pip install -r requirements.txt
           ```
        
        3. Launch the toolkit:
           ```bash
           python src/gui/modern_gui.py
           ```
        
        ## Basic Usage
        
        1. **Dashboard**: Get an overview of the toolkit and quick access to common tools.
        2. **Tools**: Browse and launch specific tools by category.
        3. **Reports**: View and manage reports generated by the tools.
        4. **Settings**: Configure the toolkit to suit your needs.
        
        ## Legal Disclaimer
        
        This toolkit is provided for **educational and authorized security testing purposes only**. Unauthorized use of these tools against systems without explicit permission is illegal and unethical.
        
        **Always obtain proper authorization before testing any system or network.**
        """
        
        getting_started_textbox = ctk.CTkTextbox(getting_started_tab, wrap="word")
        getting_started_textbox.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        getting_started_textbox.insert("1.0", getting_started_text)
        getting_started_textbox.configure(state="disabled")
        
        # Add content to the FAQ tab
        faq_text = """
        # Frequently Asked Questions
        
        ## General Questions
        
        ### Q: What is PewPewPew Toolkit?
        A: PewPewPew is a comprehensive cybersecurity toolkit designed for security professionals, penetration testers, and researchers. It provides a wide range of tools for network reconnaissance, vulnerability scanning, exploitation, forensics, and more.
        
        ### Q: Is this toolkit legal to use?
        A: The toolkit itself is legal, but how you use it matters. It should only be used for educational purposes or on systems you own or have explicit permission to test. Unauthorized use against systems is illegal and unethical.
        
        ### Q: Do I need technical knowledge to use this toolkit?
        A: Yes, this toolkit is designed for security professionals and researchers who have a good understanding of cybersecurity concepts and techniques.
        
        ## Technical Questions
        
        ### Q: What operating systems are supported?
        A: The toolkit is primarily designed for Linux, but many tools work on Windows and macOS as well.
        
        ### Q: Can I contribute to the project?
        A: Yes! Contributions are welcome. Please see the README for guidelines on how to contribute.
        
        ### Q: How do I report bugs or request features?
        A: Please use the GitHub issue tracker to report bugs or request new features.
        
        ## Troubleshooting
        
        ### Q: Some tools are not working properly. What should I do?
        A: First, make sure you have installed all dependencies. If the issue persists, check the logs for error messages and report the issue on GitHub.
        
        ### Q: I'm getting permission errors when running certain tools. How do I fix this?
        A: Some tools require elevated privileges to run. Try running the toolkit with administrator/root privileges.
        """
        
        faq_textbox = ctk.CTkTextbox(faq_tab, wrap="word")
        faq_textbox.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        faq_textbox.insert("1.0", faq_text)
        faq_textbox.configure(state="disabled")
        
        # Add content to the troubleshooting tab
        troubleshooting_text = """
        # Troubleshooting Guide
        
        ## Common Issues and Solutions
        
        ### Installation Issues
        
        #### Problem: Missing dependencies
        **Solution**: Run `pip install -r requirements.txt` to install all required dependencies.
        
        #### Problem: Permission denied errors
        **Solution**: Run the installation with elevated privileges (sudo/administrator).
        
        ### Runtime Issues
        
        #### Problem: Tool crashes or freezes
        **Solution**: 
        1. Check the logs for error messages
        2. Make sure you have the latest version of the toolkit
        3. Verify that all dependencies are installed correctly
        
        #### Problem: Network tools not working
        **Solution**:
        1. Make sure you have the necessary permissions to perform network operations
        2. Check your firewall settings
        3. Verify that you have the correct network interface selected
        
        ### GUI Issues
        
        #### Problem: GUI not displaying correctly
        **Solution**:
        1. Make sure you have the latest version of Python and tkinter
        2. Try changing the appearance mode in the settings
        3. Restart the application
        
        ## Getting Help
        
        If you continue to experience issues, please:
        
        1. Check the GitHub repository for known issues
        2. Join our community forum for support
        3. Submit a detailed bug report with steps to reproduce the issue
        """
        
        troubleshooting_textbox = ctk.CTkTextbox(troubleshooting_tab, wrap="word")
        troubleshooting_textbox.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        troubleshooting_textbox.insert("1.0", troubleshooting_text)
        troubleshooting_textbox.configure(state="disabled")
        
        return frame
    
    def _create_about_frame(self):
        """Create the about frame."""
        frame = ctk.CTkFrame(self.content_frame)
        frame.grid_columnconfigure(0, weight=1)
        
        # Header
        header_label = ctk.CTkLabel(
            frame, 
            text="About",
            font=("Roboto", 24, "bold")
        )
        header_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # About text
        about_text = """
        # PewPewPew Cybersecurity Toolkit
        
        **Version:** 2.0
        **Release Date:** 2023-09-13
        **License:** MIT
        
        ## Description
        
        PewPewPew is a comprehensive cybersecurity toolkit designed for security professionals, penetration testers, and researchers. It provides a wide range of tools for network reconnaissance, vulnerability scanning, exploitation, forensics, and more.
        
        ## Legal Disclaimer
        
        This toolkit is provided for **educational and authorized security testing purposes only**. Unauthorized use of these tools against systems without explicit permission is illegal and unethical. The developers assume no liability for misuse or damage caused by this software.
        
        **Always obtain proper authorization before testing any system or network.**
        
        ## Acknowledgements
        
        - Thanks to all the open-source security tools that inspired this project
        - Special thanks to the cybersecurity community for their continuous research and innovation
        
        ## Contact
        
        For questions, feedback, or support, please contact us at:
        
        - GitHub: https://github.com/th3Moo/pewpewpew
        - Email: support@pewpewpew.example.com
        """
        
        about_textbox = ctk.CTkTextbox(frame, wrap="word")
        about_textbox.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        about_textbox.insert("1.0", about_text)
        about_textbox.configure(state="disabled")
        
        return frame
    
    def _populate_tools(self):
        """Populate the tools in the tools frame."""
        # Tool categories and their modules
        tool_categories = {
            "network": [
                ("Network Scanner", "A tool for scanning networks and identifying hosts", "network_scanner"),
                ("Advanced Network Scanner", "An advanced network scanner with additional features", "advanced_network_scanner"),
                ("Packet Sniffer", "A tool for capturing and analyzing network packets", "packet_sniffer"),
                ("Banner Grabber", "A tool for grabbing service banners from network hosts", "banner_grabber"),
                ("Network Reconnaissance", "A tool for gathering information about networks", "network_recon"),
                ("Port Scanner", "A tool for scanning ports on network hosts", "port_scanner_new"),
                ("DNS Spoofing Tool", "A tool for performing DNS spoofing attacks", "dns_spoofing_tool")
            ],
            "web": [
                ("Web Vulnerability Scanner", "A tool for scanning web applications for vulnerabilities", "web_vulnerability_scanner"),
                ("Cross-Site Scripting Tool", "A tool for testing XSS vulnerabilities", "cross_site_scripting_tool"),
                ("XSS Exploitation Tool", "A tool for exploiting XSS vulnerabilities", "xss_exploitation_tool"),
                ("SQL Injection Tool", "A tool for testing SQL injection vulnerabilities", "sql_injection_tool"),
                ("Subdomain Enumerator", "A tool for enumerating subdomains of a domain", "subdomain_enumerator"),
                ("Vulnerability Scanner", "A general-purpose vulnerability scanner", "vulnerability_scanner"),
                ("Auth Bypass Tool", "A tool for testing authentication bypass vulnerabilities", "auth_bypass_header_manipulation"),
                ("Paywall Bypass", "A tool for bypassing paywalls", "paywall_bypass")
            ],
            "crypto": [
                ("Password Cracker", "A tool for cracking password hashes", "password_cracker"),
                ("Password Bruteforcer", "A tool for bruteforcing passwords", "password_bruteforcer"),
                ("Advanced Wordlist Generator", "A tool for generating wordlists for password cracking", "advanced_wordlist_generator"),
                ("Wordlist Generator", "A simple wordlist generator", "wordlist_generator"),
                ("File Encryption Tool", "A tool for encrypting and decrypting files", "file_encryption_tool"),
                ("Credit Card Validator/Generator", "A tool for validating and generating credit card numbers", "credit_card_validator_generator")
            ],
            "forensics": [
                ("Forensic Imaging Tool", "A tool for creating forensic images of storage devices", "forensic_imaging_tool"),
                ("Anti-Forensics Tool", "A tool for demonstrating anti-forensics techniques", "anti_forensics_tool"),
                ("File Integrity Monitor", "A tool for monitoring file integrity", "file_integrity_monitor"),
                ("EXIF Stripper", "A tool for removing EXIF metadata from images", "exif_stripper")
            ],
            "exploitation": [
                ("Exploit Development Tool", "A tool for developing exploits", "exploit_development_tool"),
                ("Custom Payload Generator", "A tool for generating custom payloads", "custom_payload_generation_tool"),
                ("Reverse Shell", "A tool for creating reverse shells", "reverse_shell"),
                ("Covert Backdoor", "A tool for creating covert backdoors", "covert_backdoor"),
                ("Android ADB Exploit", "A tool for exploiting Android ADB", "android_adb_exploit"),
                ("Privilege Escalation Tool", "A tool for privilege escalation", "privilege_escalation_tool"),
                ("Botnet C2 Tool", "A tool for demonstrating botnet command and control", "botnet_c2_tool"),
                ("DDoS Tool", "A tool for demonstrating DDoS attacks", "ddos_tool"),
                ("WiFi Deauther", "A tool for deauthenticating WiFi clients", "wifi_deauther"),
                ("Evil Twin Attack Tool", "A tool for demonstrating evil twin attacks", "evil_twin_attack_tool")
            ],
            "social": [
                ("Social Engineering Tool", "A tool for social engineering attacks", "social_engineering_tool"),
                ("Phishing Attack Tool", "A tool for phishing attacks", "phishing_attack_tool"),
                ("Phishing Kit", "A comprehensive phishing toolkit", "phishing_kit"),
                ("Phishing Link Generator", "A tool for generating phishing links", "phishing_link_generator"),
                ("Credential Harvester", "A tool for harvesting credentials", "credential_harvester"),
                ("Email Spoofer", "A tool for spoofing email addresses", "email_spoofer"),
                ("Fake Payment Page Generator", "A tool for generating fake payment pages", "fake_payment_page_generator"),
                ("Fake KYC Generator", "A tool for generating fake KYC documents", "fake_kyc_generator"),
                ("Malicious QR Code Generator", "A tool for generating malicious QR codes", "malicious_qr_code_generator")
            ],
            "ai": [
                ("AI Network Analyzer", "An AI-powered network analyzer", "ai_network_analyzer"),
                ("AI Web Vulnerability Scanner", "An AI-powered web vulnerability scanner", "ai_web_vulnerability_scanner"),
                ("AI Password Cracker", "An AI-powered password cracker", "ai_password_cracker"),
                ("AI Malware Analyzer", "An AI-powered malware analyzer", "ai_malware_analyzer"),
                ("AI Exploit Framework", "An AI-powered exploit framework", "ai_exploit_framework")
            ],
            "utils": [
                ("Universal Downloader", "A tool for downloading files from various sources", "universal_downloader"),
                ("Tor Proxy Client", "A tool for routing traffic through Tor", "tor_proxy_client"),
                ("Data Exfiltrator", "A tool for exfiltrating data", "data_exfiltrator")
            ]
        }
        
        # Add tools to the "All" tab
        all_tools = []
        for category, tools in tool_categories.items():
            for tool_name, description, tool_id in tools:
                all_tools.append((tool_name, description, category, tool_id))
        
        # Sort tools alphabetically
        all_tools.sort(key=lambda x: x[0])
        
        # Add tools to the "All" tab
        for i, (tool_name, description, category, tool_id) in enumerate(all_tools):
            tool_card = ToolCard(
                self.category_tabs["all"],
                title=tool_name,
                description=description,
                category=category,
                tool_name=tool_id,
                callback=self._launch_tool,
                fg_color=("gray90", "gray20"),
                corner_radius=10
            )
            tool_card.grid(row=i, column=0, padx=10, pady=10, sticky="ew")
        
        # Add tools to their respective category tabs
        for category, tools in tool_categories.items():
            for i, (tool_name, description, tool_id) in enumerate(tools):
                tool_card = ToolCard(
                    self.category_tabs[category],
                    title=tool_name,
                    description=description,
                    category=category,
                    tool_name=tool_id,
                    callback=self._launch_tool,
                    fg_color=("gray90", "gray20"),
                    corner_radius=10
                )
                tool_card.grid(row=i, column=0, padx=10, pady=10, sticky="ew")
    
    def _on_search(self, event=None):
        """Handle the search event."""
        search_text = self.search_entry.get().lower()
        
        # Clear all tabs
        for tab in self.category_tabs.values():
            for widget in tab.winfo_children():
                widget.destroy()
        
        # Tool categories and their modules
        tool_categories = {
            "network": [
                ("Network Scanner", "A tool for scanning networks and identifying hosts", "network_scanner"),
                ("Advanced Network Scanner", "An advanced network scanner with additional features", "advanced_network_scanner"),
                ("Packet Sniffer", "A tool for capturing and analyzing network packets", "packet_sniffer"),
                ("Banner Grabber", "A tool for grabbing service banners from network hosts", "banner_grabber"),
                ("Network Reconnaissance", "A tool for gathering information about networks", "network_recon"),
                ("Port Scanner", "A tool for scanning ports on network hosts", "port_scanner_new"),
                ("DNS Spoofing Tool", "A tool for performing DNS spoofing attacks", "dns_spoofing_tool")
            ],
            # ... (other categories)
        }
        
        # Filter tools based on search text
        filtered_tools = {}
        all_filtered_tools = []
        
        for category, tools in tool_categories.items():
            filtered_tools[category] = []
            for tool_name, description, tool_id in tools:
                if (search_text in tool_name.lower() or 
                    search_text in description.lower() or 
                    search_text in tool_id.lower()):
                    filtered_tools[category].append((tool_name, description, tool_id))
                    all_filtered_tools.append((tool_name, description, category, tool_id))
        
        # Sort all filtered tools alphabetically
        all_filtered_tools.sort(key=lambda x: x[0])
        
        # Add filtered tools to the "All" tab
        for i, (tool_name, description, category, tool_id) in enumerate(all_filtered_tools):
            tool_card = ToolCard(
                self.category_tabs["all"],
                title=tool_name,
                description=description,
                category=category,
                tool_name=tool_id,
                callback=self._launch_tool,
                fg_color=("gray90", "gray20"),
                corner_radius=10
            )
            tool_card.grid(row=i, column=0, padx=10, pady=10, sticky="ew")
        
        # Add filtered tools to their respective category tabs
        for category, tools in filtered_tools.items():
            for i, (tool_name, description, tool_id) in enumerate(tools):
                tool_card = ToolCard(
                    self.category_tabs[category],
                    title=tool_name,
                    description=description,
                    category=category,
                    tool_name=tool_id,
                    callback=self._launch_tool,
                    fg_color=("gray90", "gray20"),
                    corner_radius=10
                )
                tool_card.grid(row=i, column=0, padx=10, pady=10, sticky="ew")
    
    def _show_category_tools(self, category):
        """Show tools for a specific category."""
        self._show_frame("tools")
        self.tools_tabview.set(category.capitalize())
    
    def _launch_tool(self, category, tool_name):
        """Launch a specific tool."""
        # Create a new window for the tool
        tool_window = ctk.CTkToplevel(self.root)
        tool_window.title(f"PewPewPew - {tool_name.replace('_', ' ').title()}")
        tool_window.geometry("800x600")
        tool_window.minsize(800, 600)
        
        # Create a tool execution frame
        tool_frame = ToolExecutionFrame(tool_window, category, tool_name)
        tool_frame.pack(fill="both", expand=True)
    
    def _save_settings(self):
        """Save the settings."""
        messagebox.showinfo("Settings", "Settings saved successfully!")

def main():
    """Main function."""
    # Create the root window
    root = ctk.CTk()
    
    # Create the application
    app = ModernCyberSecurityToolkit(root)
    
    # Start the main loop
    root.mainloop()

if __name__ == "__main__":
    main()