# JSON Zip Transformer - Usage Example

## Quick Start

1. **Run the Application**
   ```bash
   python json_zip_transformer.py
   ```

2. **The GUI will open with the following interface:**
   - File selection area for both zip files
   - Progress tracking with detailed logs
   - Control buttons for processing

## Expected File Structure

### Zip File 1 Structure
```
your_data.zip
├── productOffering/
│   ├── product_001.json
│   ├── product_002.json
│   └── product_003.json
└── (other directories - will be ignored)
```

### Zip File 2 Structure
```
reference_data.zip
├── productOfferingType/
│   ├── type_001.json
│   ├── type_002.json
│   └── type_003.json
└── characteristicsList/
    ├── chars_001.json
    ├── chars_002.json
    └── chars_003.json
```

## Sample JSON Structures

### Before Transformation (Zip File 1 - productOffering/product_001.json)
```json
{
  "id": "prod-001",
  "name": "Premium Service",
  "productOfferingType": {
    "id": "285acf19-662b-45db-9ebd-1b61eaeeb376"
  },
  "productOfferingPrice": [
    {
      "id": "bee2f78a-f6ab-4d29-97f6-f349d1bc70d5",
      "name": "Standard Price",
      "price": 29.99
    },
    {
      "id": "invalid-price-id-123",
      "name": "Invalid Price",
      "price": 19.99
    }
  ]
}
```

### Reference Data (Zip File 2 - productOfferingType/type_001.json)
```json
{
  "id": "bee2f78a-f6ab-4d29-97f6-f349d1bc70d5",
  "name": "Updated Product Type",
  "description": "New product type with updated properties",
  "validFor": {
    "startDateTime": "2024-01-01T00:00:00Z"
  }
}
```

### After Transformation (Output - productOffering/product_001.json)
```json
{
  "id": "prod-001",
  "name": "Premium Service",
  "productOfferingType": {
    "id": "bee2f78a-f6ab-4d29-97f6-f349d1bc70d5",
    "name": "Updated Product Type",
    "description": "New product type with updated properties",
    "validFor": {
      "startDateTime": "2024-01-01T00:00:00Z"
    }
  },
  "productOfferingPrice": [
    {
      "id": "bee2f78a-f6ab-4d29-97f6-f349d1bc70d5",
      "name": "Standard Price",
      "price": 29.99
    }
  ]
}
```

## What the Application Does

### Step 1: Load Reference Data
- Extracts `productOfferingType/*.json` files from Zip File 2
- Extracts `characteristicsList/*.json` files from Zip File 2
- Creates lookup tables by ID for fast processing

### Step 2: Process productOffering Files
- Looks specifically for `productOffering/*.json` files in Zip File 1
- For each JSON file:
  - **productOfferingType Replacement**: Replaces the entire `productOfferingType` object with matching data from reference
  - **productOfferingPrice Filtering**: Removes entries that don't match any ID from the reference data

### Step 3: Detailed Logging
The application provides comprehensive logging showing:
- Which IDs are being replaced: `REPLACED productOfferingType ID: old-id -> new-id`
- Which productOfferingPrice entries are kept or removed
- Summary of changes for each file

### Step 4: Create Output
- Packages all modified files into a new zip
- Maintains the original directory structure from Zip File 1

## Example Log Output
```
[14:30:15] INFO: Loading reference data from Zip File 2...
[14:30:15] INFO: Found 25 productOfferingType files in reference data
[14:30:15] INFO: Found 12 characteristicsList files in reference data
[14:30:16] INFO: Loaded reference productOfferingType ID: bee2f78a-f6ab-4d29-97f6-f349d1bc70d5
[14:30:16] INFO: Available productOfferingType IDs for replacement:
[14:30:16] INFO:   - bee2f78a-f6ab-4d29-97f6-f349d1bc70d5
[14:30:16] INFO:   - other-valid-id-456
==================================================
[14:30:17] INFO: Processing file: productOffering/product_001.json
[14:30:17] INFO:   Found productOfferingType with ID: 285acf19-662b-45db-9ebd-1b61eaeeb376
[14:30:17] SUCCESS: ✓ REPLACED productOfferingType ID: 285acf19-662b-45db-9ebd-1b61eaeeb376 -> bee2f78a-f6ab-4d29-97f6-f349d1bc70d5
[14:30:17] INFO:   Found 2 productOfferingPrice entries to validate
[14:30:17] INFO:     ✓ Kept productOfferingPrice entry with ID: bee2f78a-f6ab-4d29-97f6-f349d1bc70d5
[14:30:17] WARNING:   ✗ REMOVED productOfferingPrice entry with ID: invalid-price-id-123 (not in reference)
[14:30:17] SUCCESS: SUMMARY: Kept 1 entries, REMOVED 1 entries
[14:30:17] WARNING: Removed entry IDs: ['invalid-price-id-123']
[14:30:17] INFO:   File processing complete - Modified: true
```

## Error Handling

The application handles various error conditions:
- **Missing directories**: If `productOffering/` is not found in Zip File 1, it will process all JSON files
- **Invalid JSON**: Malformed JSON files are logged as errors but don't stop processing
- **Missing reference data**: Files with no matching reference data are logged but preserved
- **File system errors**: Comprehensive error reporting with stack traces

## Tips for Best Results

1. **Verify Directory Structure**: Ensure your zip files have the expected directory structure
2. **Check JSON Format**: Make sure all JSON files are properly formatted
3. **Monitor the Log**: Watch the detailed log output to understand what changes are being made
4. **Backup Original Files**: Always keep copies of your original zip files
5. **Test with Small Dataset**: Try with a small set of files first to verify the transformation logic

## Troubleshooting

### No Files Processed
- Check that Zip File 1 contains a `productOffering/` directory with JSON files
- Verify that Zip File 2 contains `productOfferingType/` and `characteristicsList/` directories

### No Transformations Applied
- Ensure the IDs in your JSON files match those in the reference data
- Check the log output for detailed information about ID matching

### Performance Issues
- For very large zip files, the application may take several minutes to process
- Monitor system memory usage for extremely large datasets

## Getting Help

If you encounter issues:
1. Check the processing log for detailed error messages
2. Verify your file structures match the expected format
3. Try with a smaller dataset to isolate problems
4. Ensure you have sufficient disk space for temporary files during processing

