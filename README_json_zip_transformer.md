# JSON Zip Transformer

A user-friendly Python GUI application that processes two zip files containing JSON data, transforming JSON files based on productOfferingType mappings and creating a new zip file with the modified data.

## Features

- **Intuitive GUI**: Easy-to-use interface built with tkinter
- **Dual Zip Processing**: Handles two input zip files with different purposes
- **JSON Transformation**: Modifies JSON data based on business rules
- **Progress Tracking**: Real-time progress updates and detailed logging
- **Error Handling**: Comprehensive error handling with user-friendly messages
- **Directory Preservation**: Maintains original directory structure in output
- **Background Processing**: Non-blocking processing with cancellation support

## How It Works

### Input Files

1. **Zip File 1**: Contains directories with JSON files that need to be transformed
2. **Zip File 2**: Contains reference data in two specific directories:
   - `characteristicsList/` - Reference characteristics data
   - `productOfferingType/` - Product offering type mappings

### Transformation Logic

For each JSON file in Zip File 1, the application:

1. **Updates productOfferingType**: Replaces the `productOfferingType` → `id` field with corresponding data from the `productOfferingType/` directory in Zip File 2
2. **Filters productOfferingPrice**: Removes any `productOfferingPrice` entries that don't have matching `id` values in the `productOfferingType/` directory
3. **Preserves Structure**: Maintains the original directory structure from Zip File 1

### Output

Creates a new zip file containing all the transformed JSON files with the same directory structure as Zip File 1.

## Requirements

- Python 3.6 or higher
- No external dependencies required (uses only Python standard library)

## Installation

1. Download the `json_zip_transformer.py` file
2. Ensure Python 3.6+ is installed on your system
3. Run the application:

```bash
python json_zip_transformer.py
```

## Usage

1. **Launch the Application**: Run the Python script to open the GUI
2. **Select Input Files**:
   - Browse and select Zip File 1 (JSON files to transform)
   - Browse and select Zip File 2 (reference data)
3. **Choose Output Location**: Specify where to save the transformed zip file
4. **Start Processing**: Click "Start Transformation" to begin
5. **Monitor Progress**: Watch the progress bar and log output
6. **Download Results**: Once complete, find your transformed zip file at the specified location

## GUI Interface

### File Selection
- **Zip File 1**: Select the zip file containing JSON files to be transformed
- **Zip File 2**: Select the zip file containing reference data (`characteristicsList/` and `productOfferingType/` directories)
- **Output Zip File**: Choose where to save the processed zip file

### Controls
- **Start Transformation**: Begin the processing
- **Cancel**: Stop processing (if in progress)
- **Clear All**: Reset all fields and clear the log

### Progress Monitoring
- **Progress Bar**: Visual indication of processing progress
- **Status Label**: Current processing step
- **Processing Log**: Detailed log with timestamps showing all operations

## Error Handling

The application includes comprehensive error handling for:
- Invalid or corrupted zip files
- Malformed JSON files
- Missing reference data
- File system errors
- Processing interruptions

All errors are logged with detailed information to help diagnose issues.

## Example Workflow

1. Prepare your zip files:
   - Zip File 1: Contains your JSON files organized in directories
   - Zip File 2: Contains `productOfferingType/*.json` and `characteristicsList/*.json` files

2. Launch the application and select your files

3. The application will:
   - Extract both zip files
   - Load reference data from Zip File 2
   - Process each JSON file from Zip File 1
   - Apply transformations based on the business rules
   - Create a new zip file with the modified JSON files

4. Download your transformed zip file

## Technical Details

### Architecture
- **GUI Layer**: tkinter-based interface for user interaction
- **Processing Layer**: Multi-threaded processing to prevent UI freezing
- **Data Layer**: JSON parsing and transformation logic

### Performance
- Processes files in memory when possible for speed
- Uses temporary directories for large zip files
- Provides progress updates for long-running operations
- Supports cancellation of processing

### File Handling
- Preserves original file encodings
- Maintains directory structures
- Handles various JSON formatting styles
- Creates compressed output zip files

## Troubleshooting

### Common Issues

1. **"File not found" errors**: Ensure both zip files exist and are accessible
2. **"Invalid zip file" errors**: Verify that the selected files are valid zip archives
3. **JSON parsing errors**: Check that JSON files are properly formatted
4. **Memory errors**: For very large zip files, ensure sufficient system memory

### Getting Help

If you encounter issues:
1. Check the processing log for detailed error messages
2. Verify that your zip files contain the expected directory structure
3. Ensure your JSON files are properly formatted
4. Try processing with smaller zip files first

## License

This application is provided as-is for educational and practical use.

## Version History

- **v1.0**: Initial release with full functionality
  - GUI interface with tkinter
  - Dual zip file processing
  - JSON transformation logic
  - Progress tracking and error handling
  - Background processing with cancellation support

