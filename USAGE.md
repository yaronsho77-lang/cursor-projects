# JSON Zip Processor - Usage Guide

This tool processes zip files to extract specific data from JSON files and outputs the results in a CSV format that can be easily imported into Excel.

## Features

- Opens and processes zip files
- Searches for all JSON files within the zip
- Extracts specific tags from JSON files:
  - `id` tag
  - `id` of the `characteristicsList` tag
  - `name` tag  
  - `id` of the `productSpecificationType` tag
- Outputs results in CSV format for Excel import
- Handles errors gracefully (malformed JSON, missing fields)

## Usage

### Basic Usage
```bash
python json_zip_processor.py your_file.zip
```
This will create a CSV file named `your_file_extracted_data.csv`

### Custom Output File
```bash
python json_zip_processor.py your_file.zip output.csv
```
This will create a CSV file with your specified name

## Requirements

- Python 3.6 or higher
- No external dependencies required (uses only standard library)

## Output Format

The script generates a CSV file with the following columns:

| Column Name | Description |
|-------------|-------------|
| file_name | Name of the JSON file within the zip |
| id | Value of the main `id` field |
| characteristicsList_id | Value of the `id` field within `characteristicsList` |
| name | Value of the `name` field |
| productSpecificationType_id | Value of the `id` field within `productSpecificationType` |

## Example

If your zip file contains JSON files with structures like:

```json
{
    "id": "12345",
    "name": "Sample Product",
    "characteristicsList": {
        "id": "char-67890"
    },
    "productSpecificationType": {
        "id": "spec-111213"
    }
}
```

The output CSV will contain:
```
file_name,id,characteristicsList_id,name,productSpecificationType_id
sample.json,12345,char-67890,Sample Product,spec-111213
```

## Error Handling

- If a JSON file is malformed, it will be marked with "JSON_PARSE_ERROR"
- If required fields are missing, they will be left empty in the output
- If there are processing errors, they will be marked with "PROCESSING_ERROR"

## Importing to Excel

1. Open Excel
2. Go to Data → From Text/CSV
3. Select your generated CSV file
4. Follow the import wizard to load the data

The CSV uses UTF-8 encoding to handle special characters properly.

