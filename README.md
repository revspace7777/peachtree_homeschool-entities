# Homeschool Entity Finder

This project uses the Google Places API to discover homeschool-related entities in and around Cobb County, Georgia.

## Features

- **Comprehensive Search**: Uses 30+ predefined search queries covering different types of homeschool entities
- **Places API Integration**: Leverages Google Places API for accurate location-based results
- **Deduplication**: Automatically removes duplicate entities based on unique place IDs
- **Detailed Reporting**: Generates organized reports by category
- **Data Export**: Saves results to JSON format for further analysis

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **API Key**: The script is already configured with your Google Places API key.

## Usage

Run the main script:
```bash
python homeschool_entity_finder.py
```

## What It Searches For

The script searches for homeschool entities in these categories:

- **Formal Groups & Co-ops**: Homeschool co-ops, groups, enrichment programs
- **Location-Based Groups**: City-specific homeschool organizations
- **Religious & Church-Based**: Church homeschool programs and ministries
- **Activity & Specialty Providers**: Art classes, PE programs, STEM activities
- **Online Hubs & Directories**: Resources and directories

## Output

- **Console Report**: Organized display of all found entities
- **JSON File**: `homeschool_entities_results.json` with complete data
- **Deduplication**: Automatic removal of duplicate entities

## API Usage

The script uses the Google Places API `textSearch` endpoint with these fields:
- `place_id` (for deduplication)
- `name`
- `formatted_address`
- `website_uri`

## Rate Limiting

- Built-in delays between API calls to respect rate limits
- Handles pagination for complete result retrieval

## Results Structure

Each entity includes:
- Place ID (unique identifier)
- Name
- Formatted Address
- Website URL (if available)
- Query source(s) that found the entity
