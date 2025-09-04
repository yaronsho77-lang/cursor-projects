#!/usr/bin/env python3
"""
JSON Data Extractor GUI Application

This application extracts specific data from JSON files within zip archives.
It looks for JSON files containing 'containedEntityMetadata' and extracts:
1. containedEntityMetadata.path
2. containedEntityMetadata.propertySet.propertyValue.value
3. containedEntityMetadata.propertySet.parameterValue.value

The results are saved to a CSV file.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json
import zipfile
import csv
import os
from typing import List, Dict, Any
import threading


class JSONExtractorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JSON Data Extractor")
        self.root.geometry("600x400")
        self.root.resizable(True, True)
        
        # Variables
        self.zip_file_path = tk.StringVar()
        self.output_file_path = tk.StringVar()
        
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the GUI elements"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="JSON Data Extractor", font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Input zip file selection
        ttk.Label(main_frame, text="Input ZIP file:").grid(row=1, column=0, sticky=tk.W, pady=5)
        zip_entry = ttk.Entry(main_frame, textvariable=self.zip_file_path, width=50)
        zip_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 5))
        ttk.Button(main_frame, text="Browse...", command=self.browse_zip_file).grid(row=1, column=2, pady=5)
        
        # Output CSV file selection
        ttk.Label(main_frame, text="Output CSV file:").grid(row=2, column=0, sticky=tk.W, pady=5)
        csv_entry = ttk.Entry(main_frame, textvariable=self.output_file_path, width=50)
        csv_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 5))
        ttk.Button(main_frame, text="Browse...", command=self.browse_output_file).grid(row=2, column=2, pady=5)
        
        # Process button
        process_button = ttk.Button(main_frame, text="Process Files", command=self.process_files)
        process_button.grid(row=3, column=0, columnspan=3, pady=20)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to process files")
        self.status_label.grid(row=5, column=0, columnspan=3, pady=5)
        
        # Results text area
        ttk.Label(main_frame, text="Processing Log:").grid(row=6, column=0, sticky=tk.W, pady=(20, 5))
        
        # Text widget with scrollbar
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
        
        self.log_text = tk.Text(text_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Configure main_frame row weights
        main_frame.rowconfigure(7, weight=1)
        
    def browse_zip_file(self):
        """Open file dialog to select ZIP file"""
        filename = filedialog.askopenfilename(
            title="Select ZIP file",
            filetypes=[("ZIP files", "*.zip"), ("All files", "*.*")]
        )
        if filename:
            self.zip_file_path.set(filename)
            
    def browse_output_file(self):
        """Open file dialog to select output CSV file"""
        filename = filedialog.asksaveasfilename(
            title="Save CSV file as",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if filename:
            self.output_file_path.set(filename)
            
    def log_message(self, message: str):
        """Add message to log text widget"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
        
    def update_status(self, status: str):
        """Update status label"""
        self.status_label.config(text=status)
        self.root.update()
        
    def process_files(self):
        """Main processing function - runs in separate thread"""
        if not self.zip_file_path.get():
            messagebox.showerror("Error", "Please select a ZIP file")
            return
            
        if not self.output_file_path.get():
            messagebox.showerror("Error", "Please specify an output CSV file")
            return
            
        # Clear log
        self.log_text.delete(1.0, tk.END)
        
        # Start processing in separate thread
        thread = threading.Thread(target=self._process_files_thread)
        thread.daemon = True
        thread.start()
        
    def _process_files_thread(self):
        """Process files in separate thread to avoid blocking GUI"""
        try:
            self.progress.start()
            self.update_status("Processing...")
            
            zip_path = self.zip_file_path.get()
            output_path = self.output_file_path.get()
            
            self.log_message(f"Opening ZIP file: {zip_path}")
            
            if not os.path.exists(zip_path):
                raise FileNotFoundError(f"ZIP file not found: {zip_path}")
                
            extracted_data = []
            
            with zipfile.ZipFile(zip_path, 'r') as zip_file:
                json_files = [f for f in zip_file.namelist() if f.endswith('.json')]
                self.log_message(f"Found {len(json_files)} JSON files in ZIP archive")
                
                for json_filename in json_files:
                    self.log_message(f"Processing: {json_filename}")
                    
                    try:
                        with zip_file.open(json_filename) as file:
                            json_data = json.load(file)
                            
                        # Check if the JSON contains containedEntityMetadata
                        if 'containedEntityMetadata' in json_data:
                            file_data = self.extract_data_from_json(json_data, json_filename)
                            extracted_data.extend(file_data)
                            self.log_message(f"  Extracted {len(file_data)} records")
                        else:
                            self.log_message(f"  Skipped (no containedEntityMetadata found)")
                            
                    except Exception as e:
                        self.log_message(f"  Error processing {json_filename}: {str(e)}")
            
            # Write to CSV
            self.log_message(f"Writing {len(extracted_data)} records to CSV: {output_path}")
            self.write_to_csv(extracted_data, output_path)
            
            self.progress.stop()
            self.update_status("Processing completed successfully!")
            self.log_message(f"Processing completed! Total records: {len(extracted_data)}")
            
            messagebox.showinfo("Success", f"Processing completed!\nExtracted {len(extracted_data)} records to {output_path}")
            
        except Exception as e:
            self.progress.stop()
            self.update_status("Error occurred during processing")
            self.log_message(f"ERROR: {str(e)}")
            messagebox.showerror("Error", f"An error occurred: {str(e)}")
    
    def extract_data_from_json(self, json_data: Dict[str, Any], filename: str) -> List[Dict[str, str]]:
        """Extract required data from JSON file"""
        extracted_records = []
        
        # Extract entity.id from the top level of JSON
        entity_id = ''
        entity_data = json_data.get('entity', {})
        if entity_data and isinstance(entity_data, dict):
            entity_id = str(entity_data.get('id', ''))
        
        contained_metadata = json_data.get('containedEntityMetadata', [])
        
        for metadata_item in contained_metadata:
            # Get the path
            path = metadata_item.get('path', '')
            
            # Get propertySet array
            property_sets = metadata_item.get('propertySet', [])
            
            # Collect all property values and parameter values for this path
            all_property_values = []
            all_parameter_values = []
            
            # If no property sets, create a record with just the path
            if not property_sets:
                record = {
                    'filename': filename,
                    'entity_id': entity_id,
                    'path': path,
                    'property_value': '',
                    'parameter_value': ''
                }
                extracted_records.append(record)
                continue
            
            # Process all property sets for this path and collect all values
            for prop_set in property_sets:
                property_values = prop_set.get('propertyValue', [])
                parameter_values = prop_set.get('parameterValue', [])
                
                # Collect property values from this property set
                for prop_val in property_values:
                    value = prop_val.get('value', '')
                    if value and str(value) not in all_property_values:
                        all_property_values.append(str(value))
                
                # Collect parameter values from this property set
                for param_val in parameter_values:
                    value = param_val.get('value', '')
                    if value and str(value) not in all_parameter_values:
                        all_parameter_values.append(str(value))
            
            # Create single record for this path with all collected values
            record = {
                'filename': filename,
                'entity_id': entity_id,
                'path': path,
                'property_value': '; '.join(all_property_values) if all_property_values else '',
                'parameter_value': '; '.join(all_parameter_values) if all_parameter_values else ''
            }
            extracted_records.append(record)
        
        return extracted_records
    
    def write_to_csv(self, data: List[Dict[str, str]], output_path: str):
        """Write extracted data to CSV file"""
        if not data:
            self.log_message("No data to write to CSV")
            return
        
        fieldnames = ['filename', 'entity_id', 'path', 'property_value', 'parameter_value']
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)


if __name__ == "__main__":
    root = tk.Tk()
    app = JSONExtractorGUI(root)
    root.mainloop()
