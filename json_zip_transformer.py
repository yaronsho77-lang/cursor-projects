#!/usr/bin/env python3
"""
JSON Zip Transformer with GUI

This application processes two zip files containing JSON data:
- Zip File 1: Contains directories with JSON files to be modified
- Zip File 2: Contains reference data in characteristicsList/, productOfferingType/, and productOfferingPrice/ directories

The application modifies JSON files from Zip File 1 based on productOfferingType mappings
from Zip File 2 and creates a new zip file with the transformed data.

Features:
- User-friendly GUI interface
- Progress tracking and error handling
- Maintains original directory structure
- Real-time status updates

Author: AI Assistant
Date: 2024
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import zipfile
import json
import os
import tempfile
import shutil
import threading
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import traceback


class ZipTransformerGUI:
    def __init__(self, root):
        """Initialize the GUI application."""
        self.root = root
        self.root.title("JSON Zip Transformer")
        self.root.geometry("800x700")
        self.root.minsize(700, 600)
        
        # Variables for file paths
        self.zip1_path = tk.StringVar()
        self.zip2_path = tk.StringVar()
        self.output_path = tk.StringVar()
        
        # Processing state
        self.is_processing = False
        self.cancel_processing = False
        
        # Setup GUI
        self.setup_gui()
        
        # Center the window
        self.center_window()
    
    def center_window(self):
        """Center the window on the screen."""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - self.root.winfo_width()) // 2
        y = (self.root.winfo_screenheight() - self.root.winfo_height()) // 2
        self.root.geometry(f"+{x}+{y}")
    
    def setup_gui(self):
        """Setup the GUI components."""
        # Main title
        title_frame = ttk.Frame(self.root)
        title_frame.pack(pady=10, padx=20, fill='x')
        
        title_label = ttk.Label(
            title_frame, 
            text="JSON Zip Transformer", 
            font=('Arial', 16, 'bold')
        )
        title_label.pack()
        
        description_label = ttk.Label(
            title_frame,
            text="Transform JSON files and combine with reference data",
            font=('Arial', 10),
            foreground='gray'
        )
        description_label.pack(pady=(5, 0))
        
        # File selection frame
        files_frame = ttk.LabelFrame(self.root, text="File Selection", padding="10")
        files_frame.pack(pady=10, padx=20, fill='x')
        
        # Zip File 1 selection
        zip1_frame = ttk.Frame(files_frame)
        zip1_frame.pack(fill='x', pady=5)
        
        ttk.Label(zip1_frame, text="Zip File 1 (productOffering/ directory with JSON files):").pack(anchor='w')
        
        zip1_input_frame = ttk.Frame(zip1_frame)
        zip1_input_frame.pack(fill='x', pady=(5, 0))
        
        self.zip1_entry = ttk.Entry(zip1_input_frame, textvariable=self.zip1_path, width=60)
        self.zip1_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(
            zip1_input_frame, 
            text="Browse", 
            command=lambda: self.browse_file(self.zip1_path, "Select Zip File 1")
        ).pack(side='right')
        
        # Zip File 2 selection
        zip2_frame = ttk.Frame(files_frame)
        zip2_frame.pack(fill='x', pady=15)
        
        ttk.Label(zip2_frame, text="Zip File 2 (characteristicsList/ & productOfferingType/ directories):").pack(anchor='w')
        
        zip2_input_frame = ttk.Frame(zip2_frame)
        zip2_input_frame.pack(fill='x', pady=(5, 0))
        
        self.zip2_entry = ttk.Entry(zip2_input_frame, textvariable=self.zip2_path, width=60)
        self.zip2_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(
            zip2_input_frame, 
            text="Browse", 
            command=lambda: self.browse_file(self.zip2_path, "Select Zip File 2")
        ).pack(side='right')
        
        # Output file selection
        output_frame = ttk.Frame(files_frame)
        output_frame.pack(fill='x', pady=5)
        
        ttk.Label(output_frame, text="Output Zip File:").pack(anchor='w')
        
        output_input_frame = ttk.Frame(output_frame)
        output_input_frame.pack(fill='x', pady=(5, 0))
        
        self.output_entry = ttk.Entry(output_input_frame, textvariable=self.output_path, width=60)
        self.output_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(
            output_input_frame, 
            text="Browse", 
            command=self.browse_output_file
        ).pack(side='right')
        
        # Control buttons frame
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=20, padx=20, fill='x')
        
        self.process_button = ttk.Button(
            control_frame, 
            text="Start Transformation", 
            command=self.start_processing,
            style='Accent.TButton'
        )
        self.process_button.pack(side='left', padx=(0, 10))
        
        self.cancel_button = ttk.Button(
            control_frame, 
            text="Cancel", 
            command=self.cancel_process,
            state='disabled'
        )
        self.cancel_button.pack(side='left', padx=(0, 10))
        
        self.clear_button = ttk.Button(
            control_frame, 
            text="Clear All", 
            command=self.clear_all
        )
        self.clear_button.pack(side='right')
        
        # Progress frame
        progress_frame = ttk.LabelFrame(self.root, text="Progress", padding="10")
        progress_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame, 
            variable=self.progress_var, 
            maximum=100
        )
        self.progress_bar.pack(fill='x', pady=(0, 10))
        
        # Status label
        self.status_var = tk.StringVar(value="Ready to process files...")
        self.status_label = ttk.Label(progress_frame, textvariable=self.status_var)
        self.status_label.pack(anchor='w')
        
        # Log text area
        log_frame = ttk.Frame(progress_frame)
        log_frame.pack(fill='both', expand=True, pady=(10, 0))
        
        ttk.Label(log_frame, text="Processing Log:").pack(anchor='w')
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame, 
            height=15, 
            wrap='word',
            font=('Consolas', 9)
        )
        self.log_text.pack(fill='both', expand=True, pady=(5, 0))
    
    def browse_file(self, var: tk.StringVar, title: str):
        """Browse for a zip file."""
        filename = filedialog.askopenfilename(
            title=title,
            filetypes=[("Zip files", "*.zip"), ("All files", "*.*")]
        )
        if filename:
            var.set(filename)
    
    def browse_output_file(self):
        """Browse for output zip file location."""
        filename = filedialog.asksaveasfilename(
            title="Save Output Zip File",
            defaultextension=".zip",
            filetypes=[("Zip files", "*.zip"), ("All files", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
    
    def clear_all(self):
        """Clear all input fields and reset the interface."""
        if self.is_processing:
            messagebox.showwarning("Warning", "Cannot clear while processing is in progress.")
            return
            
        self.zip1_path.set("")
        self.zip2_path.set("")
        self.output_path.set("")
        self.progress_var.set(0)
        self.status_var.set("Ready to process files...")
        self.log_text.delete('1.0', tk.END)
    
    def log_message(self, message: str, level: str = "INFO"):
        """Add a message to the log with timestamp."""
        import datetime
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def update_status(self, message: str):
        """Update the status label."""
        self.status_var.set(message)
        self.root.update_idletasks()
    
    def update_progress(self, value: float):
        """Update the progress bar."""
        self.progress_var.set(value)
        self.root.update_idletasks()
    
    def validate_inputs(self) -> bool:
        """Validate that all required inputs are provided."""
        if not self.zip1_path.get().strip():
            messagebox.showerror("Error", "Please select Zip File 1.")
            return False
            
        if not self.zip2_path.get().strip():
            messagebox.showerror("Error", "Please select Zip File 2.")
            return False
            
        if not self.output_path.get().strip():
            messagebox.showerror("Error", "Please specify the output zip file location.")
            return False
        
        # Check if files exist
        if not os.path.exists(self.zip1_path.get()):
            messagebox.showerror("Error", f"Zip File 1 does not exist: {self.zip1_path.get()}")
            return False
            
        if not os.path.exists(self.zip2_path.get()):
            messagebox.showerror("Error", f"Zip File 2 does not exist: {self.zip2_path.get()}")
            return False
        
        return True
    
    def start_processing(self):
        """Start the processing in a separate thread."""
        if not self.validate_inputs():
            return
            
        self.is_processing = True
        self.cancel_processing = False
        
        # Update UI state
        self.process_button.config(state='disabled')
        self.cancel_button.config(state='normal')
        self.progress_var.set(0)
        self.log_text.delete('1.0', tk.END)
        
        # Start processing thread
        self.processing_thread = threading.Thread(
            target=self.process_files,
            daemon=True
        )
        self.processing_thread.start()
    
    def cancel_process(self):
        """Cancel the current processing."""
        self.cancel_processing = True
        self.log_message("Cancellation requested...", "WARNING")
        self.update_status("Cancelling...")
    
    def process_files(self):
        """Main processing function - runs in a separate thread."""
        try:
            processor = ZipFileProcessor(
                self.zip1_path.get(),
                self.zip2_path.get(),
                self.output_path.get(),
                self
            )
            
            success = processor.process()
            
            if success and not self.cancel_processing:
                self.log_message("Processing completed successfully!", "SUCCESS")
                self.update_status("Processing completed successfully!")
                self.update_progress(100)
                messagebox.showinfo("Success", "Files processed successfully!")
            elif self.cancel_processing:
                self.log_message("Processing was cancelled by user.", "WARNING")
                self.update_status("Processing cancelled.")
            else:
                self.log_message("Processing failed. Check the log for details.", "ERROR")
                self.update_status("Processing failed.")
                
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            self.log_message(error_msg, "ERROR")
            self.log_message(traceback.format_exc(), "ERROR")
            self.update_status("Processing failed with error.")
            messagebox.showerror("Error", error_msg)
        
        finally:
            # Reset UI state
            self.is_processing = False
            self.process_button.config(state='normal')
            self.cancel_button.config(state='disabled')


class ZipFileProcessor:
    """Handles the actual processing of zip files and JSON transformation."""
    
    def __init__(self, zip1_path: str, zip2_path: str, output_path: str, gui):
        self.zip1_path = zip1_path
        self.zip2_path = zip2_path
        self.output_path = output_path
        self.gui = gui
        
        # Data storage
        self.product_offering_types: Dict[str, Any] = {}
        self.characteristics_list: Dict[str, Any] = {}
        self.product_offering_prices: Dict[str, Any] = {}  # NEW: Store productOfferingPrice data
        
        # Progress tracking
        self.total_steps = 0
        self.current_step = 0
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message through the GUI."""
        self.gui.log_message(message, level)
    
    def update_progress(self):
        """Update the progress bar."""
        if self.total_steps > 0:
            progress = (self.current_step / self.total_steps) * 100
            self.gui.update_progress(progress)
    
    def check_cancellation(self) -> bool:
        """Check if processing should be cancelled."""
        return self.gui.cancel_processing
    
    def load_reference_data(self) -> bool:
        """Load reference data from Zip File 2."""
        self.log("Loading reference data from Zip File 2...")
        self.gui.update_status("Loading reference data...")
        
        try:
            with zipfile.ZipFile(self.zip2_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                
                # Find reference files
                pot_files = [f for f in file_list if 'productOfferingType/' in f and f.endswith('.json')]
                chars_files = [f for f in file_list if 'characteristicsList/' in f and f.endswith('.json')]
                price_files = [f for f in file_list if 'productOfferingType/' in f and f.endswith('.json')]
                
                self.log(f"Found {len(pot_files)} productOfferingType files in reference data")
                self.log(f"Found {len(chars_files)} characteristicsList files in reference data")
                self.log(f"Found {len(price_files)} productOfferingType files to extract productOfferingPrice IDs from")
                
                if len(pot_files) == 0:
                    self.log("WARNING: No productOfferingType files found in Zip File 2", "WARNING")
                
                # Load productOfferingType data
                for pot_file in pot_files:
                    if self.check_cancellation():
                        return False
                        
                    try:
                        with zip_ref.open(pot_file) as file:
                            content = file.read().decode('utf-8')
                            json_data = json.loads(content)
                            
                            if 'id' in json_data:
                                file_id = str(json_data['id'])
                                self.product_offering_types[file_id] = json_data
                                self.log(f"Loaded reference productOfferingType ID: {file_id}")
                            else:
                                self.log(f"Warning: No 'id' field found in {pot_file}", "WARNING")
                            
                    except Exception as e:
                        self.log(f"Error loading {pot_file}: {str(e)}", "WARNING")
                
                # Load characteristicsList data
                for chars_file in chars_files:
                    if self.check_cancellation():
                        return False
                        
                    try:
                        with zip_ref.open(chars_file) as file:
                            content = file.read().decode('utf-8')
                            json_data = json.loads(content)
                            
                            if 'id' in json_data:
                                file_id = str(json_data['id'])
                                self.characteristics_list[file_id] = json_data
                                self.log(f"Loaded reference characteristicsList ID: {file_id}")
                            else:
                                self.log(f"Warning: No 'id' field found in {chars_file}", "WARNING")
                            
                    except Exception as e:
                        self.log(f"Error loading {chars_file}: {str(e)}", "WARNING")
                
                # Load productOfferingPrice data from productOfferingType files
                for price_file in price_files:
                    if self.check_cancellation():
                        return False
                        
                    try:
                        with zip_ref.open(price_file) as file:
                            content = file.read().decode('utf-8')
                            json_data = json.loads(content)
                            
                            # Look for productOfferingPrice tag inside the JSON file
                            if 'productOfferingPrice' in json_data:
                                price_data = json_data['productOfferingPrice']
                                
                                # Handle both list and single object cases
                                if isinstance(price_data, list):
                                    for price_entry in price_data:
                                        if isinstance(price_entry, dict) and 'id' in price_entry:
                                            price_id = str(price_entry['id'])
                                            self.product_offering_prices[price_id] = price_entry
                                            self.log(f"Loaded reference productOfferingPrice ID: {price_id} (from {price_file})")
                                elif isinstance(price_data, dict) and 'id' in price_data:
                                    price_id = str(price_data['id'])
                                    self.product_offering_prices[price_id] = price_data
                                    self.log(f"Loaded reference productOfferingPrice ID: {price_id} (from {price_file})")
                                else:
                                    self.log(f"Warning: productOfferingPrice in {price_file} has no valid ID", "WARNING")
                            else:
                                self.log(f"Warning: No 'productOfferingPrice' field found in {price_file}", "WARNING")
                            
                    except Exception as e:
                        self.log(f"Error loading {price_file}: {str(e)}", "WARNING")
                
                self.log("=" * 50)
                self.log(f"Reference data summary:")
                self.log(f"  - {len(self.product_offering_types)} productOfferingType IDs loaded")
                self.log(f"  - {len(self.characteristics_list)} characteristicsList IDs loaded") 
                self.log(f"  - {len(self.product_offering_prices)} productOfferingPrice IDs loaded")
                
                if len(self.product_offering_types) > 0:
                    self.log("Available productOfferingType IDs for replacement:")
                    for idx, pot_id in enumerate(list(self.product_offering_types.keys())[:5]):  # Show first 5
                        self.log(f"  - {pot_id}")
                    if len(self.product_offering_types) > 5:
                        self.log(f"  ... and {len(self.product_offering_types) - 5} more IDs")
                
                if len(self.product_offering_prices) > 0:
                    self.log("Available productOfferingPrice IDs for filtering (extracted from productOfferingType files):")
                    for idx, price_id in enumerate(list(self.product_offering_prices.keys())[:5]):  # Show first 5
                        self.log(f"  - {price_id}")
                    if len(self.product_offering_prices) > 5:
                        self.log(f"  ... and {len(self.product_offering_prices) - 5} more IDs")
                
                self.log("=" * 50)
                return True
                
        except Exception as e:
            self.log(f"Error loading reference data: {str(e)}", "ERROR")
            return False
    
    def transform_json_file(self, json_data: Dict[str, Any], file_path: str) -> Tuple[Dict[str, Any], bool]:
        """Transform a single JSON file according to the business rules."""
        modified = False
        self.log(f"Processing file: {file_path}")
        
        try:
            # Step 1: Replace productOfferingType ID with ID from productOfferingType directory in Zip File 2
            if 'productOfferingType' in json_data and isinstance(json_data['productOfferingType'], dict):
                if 'id' in json_data['productOfferingType']:
                    old_id = str(json_data['productOfferingType']['id'])
                    self.log(f"  Found productOfferingType with ID: {old_id}")
                    
                    # Get the first available ID from the productOfferingType reference data (second zip file)
                    if len(self.product_offering_types) > 0:
                        # Use the first productOfferingType ID from the second zip file
                        new_id = list(self.product_offering_types.keys())[0]
                        
                        # Simply replace the ID - keep everything else the same
                        json_data['productOfferingType']['id'] = new_id
                        modified = True
                        
                        self.log(f"  ✓ REPLACED productOfferingType ID: {old_id} -> {new_id}", "SUCCESS")
                    else:
                        self.log(f"  ⚠ No productOfferingType IDs found in second zip file", "WARNING")
                else:
                    self.log("  No 'id' field found in productOfferingType", "WARNING")
            else:
                self.log("  No productOfferingType field found")
            
            # Step 2: Filter productOfferingPrice entries based on IDs from productOfferingPrice directory in Zip File 2
            if 'productOfferingPrice' in json_data:
                if isinstance(json_data['productOfferingPrice'], list):
                    original_count = len(json_data['productOfferingPrice'])
                    self.log(f"  Found {original_count} productOfferingPrice entries to validate")
                    
                    # Get all IDs from first zip file (current file being processed)
                    first_zip_price_ids = []
                    for price_entry in json_data['productOfferingPrice']:
                        if isinstance(price_entry, dict) and 'id' in price_entry:
                            first_zip_price_ids.append(str(price_entry['id']))
                    
                    # Get all valid IDs from productOfferingPrice reference data (from second zip file)
                    valid_price_ids = set(self.product_offering_prices.keys())
                    
                    self.log("  📋 COMPARISON DETAILS:")
                    self.log(f"  IDs from FIRST zip file (productOffering/ directory): {len(first_zip_price_ids)} entries")
                    for i, price_id in enumerate(first_zip_price_ids):
                        self.log(f"    {i+1}. {price_id}")
                    
                    self.log(f"  IDs from SECOND zip file (productOfferingPrice/ directory): {len(valid_price_ids)} entries")
                    if len(valid_price_ids) > 0:
                        for i, valid_id in enumerate(list(valid_price_ids)[:10]):  # Show first 10
                            self.log(f"    {i+1}. {valid_id}")
                        if len(valid_price_ids) > 10:
                            self.log(f"    ... and {len(valid_price_ids) - 10} more IDs")
                    else:
                        self.log(f"    (No reference IDs found)", "WARNING")
                    
                    self.log("  🔍 FILTERING RESULTS:")
                    
                    valid_prices = []
                    removed_entries = []
                    
                    for price_entry in json_data['productOfferingPrice']:
                        if isinstance(price_entry, dict) and 'id' in price_entry:
                            price_id = str(price_entry['id'])
                            
                            # Keep only entries that match IDs from productOfferingPrice directory in Zip File 2
                            if price_id in valid_price_ids:
                                valid_prices.append(price_entry)
                                self.log(f"    ✓ KEPT: {price_id} (FOUND in productOfferingPrice tags from second zip)")
                            else:
                                removed_entries.append(price_id)
                                self.log(f"    ✗ REMOVED: {price_id} (NOT FOUND in productOfferingPrice tags from second zip)")
                        else:
                            self.log(f"    ✗ REMOVED: Entry with no valid ID")
                    
                    json_data['productOfferingPrice'] = valid_prices
                    
                    if len(valid_prices) != original_count:
                        modified = True
                        removed_count = original_count - len(valid_prices)
                        self.log(f"  📊 SUMMARY: Kept {len(valid_prices)} entries, REMOVED {removed_count} entries", "SUCCESS")
                        if removed_entries:
                            self.log(f"  Removed entry IDs: {removed_entries}", "INFO")
                    else:
                        self.log(f"  ✓ All productOfferingPrice entries were valid - no removals needed")
                        
                elif isinstance(json_data['productOfferingPrice'], dict):
                    # Handle single productOfferingPrice entry
                    if 'id' in json_data['productOfferingPrice']:
                        price_id = str(json_data['productOfferingPrice']['id'])
                        valid_price_ids = set(self.product_offering_prices.keys())
                        
                        self.log("  📋 COMPARISON DETAILS (Single Entry):")
                        self.log(f"  ID from FIRST zip file: {price_id}")
                        self.log(f"  IDs from SECOND zip file (productOfferingPrice tags within productOfferingType/ files): {len(valid_price_ids)} entries")
                        if len(valid_price_ids) > 0:
                            reference_list = list(valid_price_ids)[:5]  # Show first 5
                            self.log(f"    Reference IDs: {reference_list}")
                            if len(valid_price_ids) > 5:
                                self.log(f"    ... and {len(valid_price_ids) - 5} more")
                        
                        self.log("  🔍 FILTERING RESULT:")
                        
                        if price_id not in valid_price_ids:
                            self.log(f"    ✗ REMOVED: {price_id} (NOT FOUND in productOfferingPrice tags from second zip)")
                            del json_data['productOfferingPrice']
                            modified = True
                        else:
                            self.log(f"    ✓ KEPT: {price_id} (FOUND in productOfferingPrice tags from second zip)")
                    else:
                        self.log(f"  ✗ REMOVED single productOfferingPrice entry (no valid ID)")
                        del json_data['productOfferingPrice']
                        modified = True
            else:
                self.log("  No productOfferingPrice field found")
            
            self.log(f"  File processing complete - Modified: {modified}")
            self.log("-" * 40)
            
            return json_data, modified
            
        except Exception as e:
            self.log(f"Error transforming JSON file {file_path}: {str(e)}", "ERROR")
            self.log(traceback.format_exc(), "ERROR")
            return json_data, False
    
    def process(self) -> bool:
        """Main processing function."""
        try:
            # Step 1: Load reference data
            self.current_step = 0
            self.total_steps = 3  # Will be updated once we know file count
            self.update_progress()
            
            if not self.load_reference_data():
                return False
            
            if self.check_cancellation():
                return False
            
            # Step 2: Process Zip File 1 (specifically productOffering/ directory)
            self.current_step = 1
            self.update_progress()
            self.log("Processing Zip File 1 (looking for productOffering/ directory)...")
            self.gui.update_status("Processing JSON files from productOffering directory...")
            
            # Create temporary directory for processing
            with tempfile.TemporaryDirectory() as temp_dir:
                extract_dir = os.path.join(temp_dir, "extracted")
                os.makedirs(extract_dir)
                
                # Extract Zip File 1
                with zipfile.ZipFile(self.zip1_path, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
                    file_list = zip_ref.namelist()
                    
                    # Filter for JSON files specifically in productOffering directory
                    productoffering_json_files = [f for f in file_list if 'productOffering/' in f and f.endswith('.json')]
                    all_json_files = [f for f in file_list if f.endswith('.json')]
                    
                    self.log(f"Total JSON files in Zip File 1: {len(all_json_files)}")
                    self.log(f"JSON files in productOffering/ directory: {len(productoffering_json_files)}")
                    
                    if len(productoffering_json_files) == 0:
                        self.log("WARNING: No JSON files found in productOffering/ directory!", "WARNING")
                        self.log("Available directories in Zip File 1:")
                        dirs = set()
                        for f in file_list:
                            if '/' in f:
                                dir_name = f.split('/')[0]
                                dirs.add(dir_name)
                        for dir_name in sorted(dirs):
                            self.log(f"  - {dir_name}/")
                        
                        # Process all JSON files instead
                        self.log("Processing all JSON files instead of just productOffering/ directory...", "WARNING")
                        json_files_to_process = all_json_files
                    else:
                        json_files_to_process = productoffering_json_files
                        self.log(f"Files to process from productOffering/ directory:")
                        for i, f in enumerate(productoffering_json_files[:5]):  # Show first 5
                            self.log(f"  - {f}")
                        if len(productoffering_json_files) > 5:
                            self.log(f"  ... and {len(productoffering_json_files) - 5} more files")
                    
                    self.total_steps = 2 + len(json_files_to_process)  # Load ref + process files + create zip
                    self.log("=" * 50)
                
                # Process each JSON file
                processed_count = 0
                modified_count = 0
                
                for json_file in json_files_to_process:
                    if self.check_cancellation():
                        return False
                    
                    self.current_step += 1
                    self.update_progress()
                    
                    file_path = os.path.join(extract_dir, json_file)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            json_data = json.load(f)
                        
                        # Transform the JSON data (pass the relative file path for logging)
                        transformed_data, was_modified = self.transform_json_file(json_data, json_file)
                        
                        if was_modified:
                            # Write back the modified JSON
                            with open(file_path, 'w', encoding='utf-8') as f:
                                json.dump(transformed_data, f, indent=2, ensure_ascii=False)
                            modified_count += 1
                        
                        processed_count += 1
                        
                        if processed_count % 10 == 0:  # Progress update every 10 files
                            self.log(f"PROGRESS: Processed {processed_count}/{len(json_files_to_process)} files...", "INFO")
                    
                    except Exception as e:
                        self.log(f"Error processing {json_file}: {str(e)}", "ERROR")
                        self.log(traceback.format_exc(), "ERROR")
                
                self.log("=" * 50)
                self.log(f"PROCESSING COMPLETE: {processed_count} files processed, {modified_count} files modified", "SUCCESS")
                
                if self.check_cancellation():
                    return False
                
                # Step 3: Create output zip
                self.current_step += 1
                self.update_progress()
                self.log("Creating output zip file...")
                self.gui.update_status("Creating output zip file...")
                
                # Create the output zip file with content from both zip files
                with zipfile.ZipFile(self.output_path, 'w', zipfile.ZIP_DEFLATED) as zip_out:
                    # First, add all transformed files from Zip File 1
                    self.log("Adding transformed files from Zip File 1...")
                    files_added_zip1 = 0
                    
                    for root, dirs, files in os.walk(extract_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            # Calculate the relative path to maintain directory structure
                            arc_path = os.path.relpath(file_path, extract_dir)
                            zip_out.write(file_path, arc_path)
                            files_added_zip1 += 1
                    
                    self.log(f"Added {files_added_zip1} files from Zip File 1 (transformed)")
                    
                    # Second, add all original content from Zip File 2
                    self.log("Adding original content from Zip File 2...")
                    files_added_zip2 = 0
                    
                    with zipfile.ZipFile(self.zip2_path, 'r') as zip2_ref:
                        for file_info in zip2_ref.filelist:
                            # Read the file from zip2
                            file_data = zip2_ref.read(file_info.filename)
                            
                            # Add it to the output zip, preserving the original path
                            zip_out.writestr(file_info, file_data)
                            files_added_zip2 += 1
                    
                    self.log(f"Added {files_added_zip2} files from Zip File 2 (original reference data)")
                    self.log(f"Total files in output zip: {files_added_zip1 + files_added_zip2}")
                
                self.log(f"Output zip created: {self.output_path}")
                self.log("✓ Output contains: Transformed files from Zip File 1 + Original content from Zip File 2", "SUCCESS")
                
                # Final progress update
                self.current_step = self.total_steps
                self.update_progress()
                
                return True
                
        except Exception as e:
            self.log(f"Processing failed: {str(e)}", "ERROR")
            self.log(traceback.format_exc(), "ERROR")
            return False


def main():
    """Main function to run the application."""
    # Create the main window
    root = tk.Tk()
    
    # Configure ttk styles for better appearance
    style = ttk.Style()
    style.theme_use('clam')  # Use a modern theme
    
    # Create and run the application
    app = ZipTransformerGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("\nApplication closed by user.")


if __name__ == "__main__":
    main()