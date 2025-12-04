import sys
import json
import os
import subprocess
from pathlib import Path
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QPushButton, QLabel, QFileDialog, QMessageBox
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont


class StartupLauncherApp(QMainWindow):
    """
    Main application window for managing programs to launch 5 minutes after startup.
    """
    
    def __init__(self):
        super().__init__()
        
        # Configuration file path (stored in user's home directory)
        self.config_file = Path.home() / "startup_launcher_config.json"
        
        # List to store program paths
        self.programs = []
        
        # Flag to track if programs have been launched
        self.programs_launched = False
        
        # Initialize UI
        self.init_ui()
        
        # Load saved configuration
        self.load_config()
        
        # Start 5-minute timer for auto-launch
        self.start_launch_timer()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Startup Program Launcher")
        self.setGeometry(100, 100, 700, 500)
        
        # Set window style
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F5F5F5;
            }
            QLabel {
                color: #333333;
                font-family: Arial, sans-serif;
            }
            QPushButton {
                background-color: #6B9BD1;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-family: Arial, sans-serif;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5A8BC4;
            }
            QPushButton:pressed {
                background-color: #4A7BB3;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #CCCCCC;
                border-radius: 6px;
                padding: 5px;
                font-family: Arial, sans-serif;
                font-size: 11px;
            }
        """)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Title label
        title_label = QLabel("Select programs to launch automatically 5 minutes after startup")
        title_font = QFont("Arial", 14, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # List widget for programs (scrollable)
        self.program_list = QListWidget()
        self.program_list.setMinimumHeight(250)
        main_layout.addWidget(self.program_list)
        
        # Button layout for list management
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # Add Program button
        self.add_button = QPushButton("Add Program")
        self.add_button.clicked.connect(self.add_program)
        button_layout.addWidget(self.add_button)
        
        # Remove Selected button
        self.remove_button = QPushButton("Remove Selected")
        self.remove_button.clicked.connect(self.remove_program)
        button_layout.addWidget(self.remove_button)
        
        # Move Up button
        self.move_up_button = QPushButton("Move Up")
        self.move_up_button.clicked.connect(self.move_up)
        button_layout.addWidget(self.move_up_button)
        
        # Move Down button
        self.move_down_button = QPushButton("Move Down")
        self.move_down_button.clicked.connect(self.move_down)
        button_layout.addWidget(self.move_down_button)
        
        main_layout.addLayout(button_layout)
        
        # Save Configuration button
        self.save_button = QPushButton("Save Configuration")
        self.save_button.clicked.connect(self.save_config)
        self.save_button.setStyleSheet("""
            QPushButton {
                background-color: #7CB894;
                font-size: 13px;
                padding: 12px 20px;
            }
            QPushButton:hover {
                background-color: #6CA784;
            }
            QPushButton:pressed {
                background-color: #5C9774;
            }
        """)
        main_layout.addWidget(self.save_button)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        status_font = QFont("Arial", 10)
        self.status_label.setFont(status_font)
        self.status_label.setStyleSheet("color: #666666; padding: 5px;")
        main_layout.addWidget(self.status_label)
        
        central_widget.setLayout(main_layout)
    
    def add_program(self):
        """Open file dialog to add a program to the list."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Program",
            "",
            "Executable Files (*.exe);;Shortcuts (*.lnk);;All Files (*.*)"
        )
        
        if file_path:
            if file_path not in self.programs:
                self.programs.append(file_path)
                self.program_list.addItem(file_path)
                self.show_status("Program added successfully", "#7CB894")
            else:
                self.show_status("Program already in list", "#D19B6B")
    
    def remove_program(self):
        """Remove the selected program from the list."""
        current_row = self.program_list.currentRow()
        
        if current_row >= 0:
            self.program_list.takeItem(current_row)
            del self.programs[current_row]
            self.show_status("Program removed successfully", "#7CB894")
        else:
            self.show_status("Please select a program to remove", "#D19B6B")
    
    def move_up(self):
        """Move the selected program up in the list."""
        current_row = self.program_list.currentRow()
        
        if current_row > 0:
            # Swap in programs list
            self.programs[current_row], self.programs[current_row - 1] = \
                self.programs[current_row - 1], self.programs[current_row]
            
            # Update UI
            item = self.program_list.takeItem(current_row)
            self.program_list.insertItem(current_row - 1, item)
            self.program_list.setCurrentRow(current_row - 1)
            
            self.show_status("Program moved up", "#7CB894")
    
    def move_down(self):
        """Move the selected program down in the list."""
        current_row = self.program_list.currentRow()
        
        if current_row >= 0 and current_row < len(self.programs) - 1:
            # Swap in programs list
            self.programs[current_row], self.programs[current_row + 1] = \
                self.programs[current_row + 1], self.programs[current_row]
            
            # Update UI
            item = self.program_list.takeItem(current_row)
            self.program_list.insertItem(current_row + 1, item)
            self.program_list.setCurrentRow(current_row + 1)
            
            self.show_status("Program moved down", "#7CB894")
    
    def save_config(self):
        """Save the program list to a JSON configuration file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.programs, f, indent=4)
            self.show_status("Configuration saved successfully", "#7CB894")
        except Exception as e:
            self.show_status(f"Error saving configuration: {str(e)}", "#D16B6B")
    
    def load_config(self):
        """Load the program list from the JSON configuration file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    self.programs = json.load(f)
                
                # Populate the list widget
                for program in self.programs:
                    self.program_list.addItem(program)
                
                self.show_status(f"Loaded {len(self.programs)} program(s) from configuration", "#6B9BD1")
            except Exception as e:
                self.show_status(f"Error loading configuration: {str(e)}", "#D16B6B")
        else:
            self.show_status("No saved configuration found. Add programs to get started.", "#6B9BD1")
    
    def start_launch_timer(self):
        """Start a timer to launch programs after 5 minutes (300 seconds)."""
        # Use QTimer to avoid freezing the GUI
        self.launch_timer = QTimer(self)
        self.launch_timer.timeout.connect(self.launch_programs)
        self.launch_timer.setSingleShot(True)  # Fire only once
        self.launch_timer.start(300000)  # 300,000 milliseconds = 5 minutes
        
        self.show_status("Programs will launch in 5 minutes...", "#6B9BD1")
    
    def launch_programs(self):
        """Launch all programs in the list."""
        if self.programs_launched:
            return  # Already launched, don't launch again
        
        self.programs_launched = True
        launched_count = 0
        failed_programs = []
        
        for program_path in self.programs:
            try:
                # Check if the file exists
                if not os.path.exists(program_path):
                    failed_programs.append(f"{program_path} (file not found)")
                    continue
                
                # Launch the program
                if program_path.lower().endswith('.lnk'):
                    # For shortcuts, use os.startfile
                    os.startfile(program_path)
                else:
                    # For executables, use subprocess
                    subprocess.Popen([program_path])
                
                launched_count += 1
                
            except Exception as e:
                failed_programs.append(f"{program_path} ({str(e)})")
        
        # Show status message
        if launched_count > 0:
            self.show_status(f"Successfully launched {launched_count} program(s)", "#7CB894")
        
        # Show errors if any
        if failed_programs:
            error_message = "Failed to launch the following programs:\n\n" + "\n".join(failed_programs)
            QMessageBox.warning(self, "Launch Errors", error_message)
    
    def show_status(self, message, color="#666666"):
        """Display a status message in the status label."""
        self.status_label.setText(message)
        self.status_label.setStyleSheet(f"color: {color}; padding: 5px;")


def main():
    """Main entry point for the application."""
    app = QApplication(sys.argv)
    
    # Set application-wide font
    app.setFont(QFont("Arial", 10))
    
    window = StartupLauncherApp()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()