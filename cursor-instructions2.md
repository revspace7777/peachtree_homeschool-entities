Prompt for Cursr Agent: Homeschool Entity Discovery (Places API)

▶️ Your single objective is to use the Google Places API to find homeschool-related entities in and around Cobb County, Georgia, and compile a clean, deduplicated list of them.
The most important piece of information to retrieve for each entity is its website URL.

1. Configuration & API Instructions

API to Use: You will only use the Google Places API (specifically, the textSearch function).
Data Fields to Request: To manage costs and efficiency, you must request only the following fields for each place in your API call's field mask:
places.id (for deduplication)
places.name
places.formattedAddress
places.websiteUri (the website URL)
Handling Missing Websites: For each place found, extract its data. If a website URL (websiteUri) is not available, record the field as blank or null but still include the entity in your final list. Do not discard entities that lack a website.

2. Input: Search Queries

Use the following list of search queries as your input for the Places API textSearch calls.

Python


search_queries = [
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

    # Target: Activity & Specialty Providers
    '"homeschool art class" "Cobb County"',
    '"homeschool PE class" "Marietta"',
    '"homeschool music lessons" "Acworth"',
    '"homeschool STEM program" "Kennesaw"',
    '"homeschool theater" "Cobb County"',
    '"homeschool sports league" "Cobb County"',
    '"homeschool day" "gym" "Cobb County"',
]



3. Execution Steps

Follow this process precisely:
Initialize a master list to store all raw results from the API calls.
Iterate through each query in the search_queries list provided above.
For each query, execute a textSearch request against the Google Places API. Remember to handle pagination to retrieve all available results for that query.
Parse the results from each API call. For every place returned, extract the four specified fields (id, name, formattedAddress, websiteUri) and add it to your master list.
After completing all API calls for all queries, deduplicate the master list. The most reliable method is to remove any duplicate entries based on the unique place.id.
Present the final, clean list of unique entities and their corresponding data as your output.
