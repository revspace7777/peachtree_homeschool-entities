#!/usr/bin/env python3
"""
Homeschool Entity Finder using Google Places API
Searches for homeschool-related entities in and around Cobb County, Georgia
"""

import requests
import json
import time
import csv
from typing import List, Dict, Any
from dataclasses import dataclass
from collections import defaultdict

@dataclass
class HomeschoolEntity:
    """Data structure for homeschool entities"""
    place_id: str
    name: str
    formatted_address: str
    website_uri: str = ""
    query_source: str = ""

class HomeschoolEntityFinder:
    """Main class for finding homeschool entities using Google Places API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
        self.master_list = []
        self.entities_by_id = {}
        
        # Search queries organized by target type
        self.search_queries = [
            # Target: Formal Homeschool Groups & Co-ops
            '"Cobb County" homeschool co-op',
            '"Cobb County" homeschool group',
            '"Cobb County" homeschool enrichment program',
            '"Cobb County" homeschool academy',
            '"Cobb County" homeschool support group',
            '"Cobb County" homeschool association',
            '"Cobb County" homeschool tutorial program',

            # Target: Location-Based Groups (Cities)
            '"Marietta GA" homeschool group',
            '"Acworth" homeschool co-op',
            '"Kennesaw" homeschool meetup',
            '"Smyrna" homeschool program',
            '"Powder Springs" homeschool group',
            '"Marietta GA" homeschool co-op',
            '"Acworth" homeschool group',
            '"Kennesaw" homeschool program',

            # Target: Religious & Church-Based Programs
            '"church homeschool program" "Marietta GA"',
            '"Christian homeschool co-op" "Cobb County"',
            '"church homeschool program" "Cobb County"',
            '"homeschool ministry" "Cobb County"',
            '"umbrella school" "Cobb County GA"',
            '"private school satellite program" "Cobb County"',

            # Target: Activity & Specialty Providers
            '"homeschool art class" "Cobb County"',
            '"homeschool PE class" "Marietta"',
            '"homeschool music lessons" "Acworth"',
            '"homeschool STEM program" "Kennesaw"',
            '"homeschool theater" "Cobb County"',
            '"homeschool sports league" "Cobb County"',
            '"homeschool day" "gym" "Cobb County"',

            # Target: Online Hubs & Directories
            '"Cobb County homeschool resources"',
            '"Cobb County homeschool directory"',
            '"Georgia homeschool groups list"',
            '"homeschool field trips" "Atlanta"',
        ]
    
    def search_places(self, query: str) -> List[Dict[str, Any]]:
        """Execute a single Places API textSearch request"""
        params = {
            'query': query,
            'key': self.api_key,
            'fields': 'place_id,name,formatted_address,website_uri'
        }
        
        all_results = []
        next_page_token = None
        
        try:
            while True:
                if next_page_token:
                    params['pagetoken'] = next_page_token
                    # Places API requires a short delay between requests
                    time.sleep(2)
                
                response = requests.get(self.base_url, params=params)
                response.raise_for_status()
                
                data = response.json()
                
                if data['status'] != 'OK':
                    print(f"API Error for query '{query}': {data['status']}")
                    break
                
                # Add results to our collection
                if 'results' in data:
                    all_results.extend(data['results'])
                
                # Check for next page
                next_page_token = data.get('next_page_token')
                if not next_page_token:
                    break
                    
        except requests.exceptions.RequestException as e:
            print(f"Request failed for query '{query}': {e}")
        except Exception as e:
            print(f"Unexpected error for query '{query}': {e}")
        
        return all_results
    
    def process_search_results(self, results: List[Dict[str, Any]], query: str):
        """Process and deduplicate search results"""
        for result in results:
            place_id = result.get('place_id')
            
            if not place_id:
                continue
                
            # Create entity object
            entity = HomeschoolEntity(
                place_id=place_id,
                name=result.get('name', ''),
                formatted_address=result.get('formatted_address', ''),
                website_uri=result.get('website_uri', ''),
                query_source=query
            )
            
            # Check if we already have this entity (deduplication)
            if place_id not in self.entities_by_id:
                self.entities_by_id[place_id] = entity
                self.master_list.append(entity)
                
                # Display entity details immediately
                print(f"\n🔍 NEW ENTITY FOUND:")
                print(f"   Name: {entity.name}")
                print(f"   Address: {entity.formatted_address}")
                if entity.website_uri:
                    print(f"   Website: {entity.website_uri}")
                else:
                    print(f"   Website: Not available")
                print(f"   Found via: {query}")
                print(f"   Total entities so far: {len(self.master_list)}")
                print("-" * 60)
                
                # Save to file immediately
                self.save_entity_to_file(entity)
                
            else:
                # Update query source if this is a new query that found the same entity
                existing_entity = self.entities_by_id[place_id]
                if query not in existing_entity.query_source:
                    existing_entity.query_source += f"; {query}"
                    print(f"📝 Updated entity: {existing_entity.name} (found via additional query)")
                    # Update the file with the new query source
                    self.update_entity_in_file(existing_entity)
    
    def execute_all_searches(self):
        """Execute searches for all queries"""
        print(f"Starting search for {len(self.search_queries)} queries...")
        print("=" * 60)
        
        for i, query in enumerate(self.search_queries, 1):
            print(f"\n[{i}/{len(self.search_queries)}] Searching: {query}")
            
            results = self.search_places(query)
            if results:
                print(f"  Found {len(results)} results")
                self.process_search_results(results, query)
            else:
                print("  No results found")
            
            # Rate limiting to be respectful to the API
            time.sleep(1)
        
        print("\n" + "=" * 60)
        print(f"Search completed! Found {len(self.master_list)} unique entities")
    
    def generate_report(self) -> str:
        """Generate a comprehensive report of findings"""
        report = []
        report.append("HOMESCHOOL ENTITIES IN COBB COUNTY, GA")
        report.append("=" * 50)
        report.append(f"Total Unique Entities Found: {len(self.master_list)}")
        report.append("")
        
        # Group by category for better organization
        categories = defaultdict(list)
        
        for entity in self.master_list:
            # Determine category based on name/query source
            if any(term in entity.name.lower() for term in ['co-op', 'coop', 'group', 'association']):
                category = "Formal Groups & Co-ops"
            elif any(term in entity.name.lower() for term in ['church', 'christian', 'ministry']):
                category = "Religious & Church-Based"
            elif any(term in entity.name.lower() for term in ['art', 'music', 'stem', 'pe', 'sports', 'theater']):
                category = "Activity & Specialty Providers"
            elif any(term in entity.name.lower() for term in ['academy', 'school', 'tutorial']):
                category = "Educational Programs"
            else:
                category = "Other"
            
            categories[category].append(entity)
        
        # Print organized results
        for category, entities in categories.items():
            if entities:
                report.append(f"\n{category.upper()}")
                report.append("-" * len(category))
                
                for entity in entities:
                    report.append(f"\nName: {entity.name}")
                    report.append(f"Address: {entity.formatted_address}")
                    if entity.website_uri:
                        report.append(f"Website: {entity.website_uri}")
                    else:
                        report.append("Website: Not available")
                    report.append(f"Found via: {entity.query_source}")
        
        return "\n".join(report)
    
    def save_entity_to_file(self, entity: HomeschoolEntity):
        """Save a single entity to file immediately"""
        filename = "homeschool_entities_live.json"
        
        # Read existing data if file exists
        existing_data = []
        try:
            with open(filename, 'r') as f:
                existing_data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        
        # Add new entity
        entity_data = {
            'place_id': entity.place_id,
            'name': entity.name,
            'formatted_address': entity.formatted_address,
            'website_uri': entity.website_uri,
            'query_source': entity.query_source,
            'discovered_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Check if entity already exists and update it
        entity_exists = False
        for i, existing in enumerate(existing_data):
            if existing['place_id'] == entity.place_id:
                existing_data[i] = entity_data
                entity_exists = True
                break
        
        if not entity_exists:
            existing_data.append(entity_data)
        
        # Save updated data
        with open(filename, 'w') as f:
            json.dump(existing_data, f, indent=2)
        
        print(f"💾 Saved to {filename}")
    
    def update_entity_in_file(self, entity: HomeschoolEntity):
        """Update an existing entity in the file"""
        filename = "homeschool_entities_live.json"
        
        try:
            with open(filename, 'r') as f:
                existing_data = json.load(f)
            
            # Update the entity
            for i, existing in enumerate(existing_data):
                if existing['place_id'] == entity.place_id:
                    existing_data[i]['query_source'] = entity.query_source
                    existing_data[i]['updated_at'] = time.strftime('%Y-%m-%d %H:%M:%S')
                    break
            
            with open(filename, 'w') as f:
                json.dump(existing_data, f, indent=2)
                
        except (FileNotFoundError, json.JSONDecodeError):
            # If file doesn't exist, create it with this entity
            self.save_entity_to_file(entity)
    
    def save_results(self, filename: str = "homeschool_entities_results.json"):
        """Save final results to JSON file"""
        results_data = []
        for entity in self.master_list:
            results_data.append({
                'place_id': entity.place_id,
                'name': entity.name,
                'formatted_address': entity.formatted_address,
                'website_uri': entity.website_uri,
                'query_source': entity.query_source
            })
        
        with open(filename, 'w') as f:
            json.dump(results_data, f, indent=2)
        
        print(f"\nFinal results saved to {filename}")
    
    def export_to_csv(self, filename: str = "homeschool_entities.csv"):
        """Export results to CSV file"""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['place_id', 'name', 'formatted_address', 'website_uri', 'query_source']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for entity in self.master_list:
                writer.writerow({
                    'place_id': entity.place_id,
                    'name': entity.name,
                    'formatted_address': entity.formatted_address,
                    'website_uri': entity.website_uri,
                    'query_source': entity.query_source
                })
        
        print(f"CSV export saved to {filename}")

def main():
    """Main execution function"""
    # Your Google Places API key
    API_KEY = "AIzaSyCKj2joDihjTqqzEVkeuibcRkCagNfA3Js"
    
    # Initialize the finder
    finder = HomeschoolEntityFinder(API_KEY)
    
    # Execute all searches
    finder.execute_all_searches()
    
    # Generate and display report
    report = finder.generate_report()
    print("\n" + report)
    
    # Save results to file
    finder.save_results()
    
    # Export to CSV
    finder.export_to_csv()
    
    print(f"\n✅ Task completed! Found {len(finder.master_list)} unique homeschool entities.")
    print(f"📁 Results saved to:")
    print(f"   - homeschool_entities_live.json (live updates)")
    print(f"   - homeschool_entities_results.json (final results)")
    print(f"   - homeschool_entities.csv (CSV export)")

if __name__ == "__main__":
    main()
