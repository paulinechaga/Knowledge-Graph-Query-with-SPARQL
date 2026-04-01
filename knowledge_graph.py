import requests
import re
from datetime import datetime

def get_wikidata_id(entity_name: str):
    url = "https://www.wikidata.org/w/api.php"
    params = {
        "action": "wbsearchentities",
        "search": entity_name,
        "language": "en",
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "MyWikidataBot/1.0 (contact@example.com)" 
    }
    response = requests.get(url, params=params, headers=headers)
    
    if response.status_code != 200 or not response.text.strip():
        print("Empty or bad response from Wikidata API")
        return None
    
    results = response.json().get("search", [])
    return results[0]["id"] if results else None

def ask(question: str, endpoint: str = 'https://query.wikidata.org/sparql'):
    question = question.lower().strip()
    question = re.sub(r'[^\w\s]', '', question)

    patterns = {
        r'how old is (.+)':                'age',
        r'what age is (.+)':               'age',
        r'what is the population of (.+)': 'population',
    }

    sparql_templates = {
        'age': """
            SELECT ?dob WHERE {{
              wd:{qid} wdt:P569 ?dob.
            }}
            LIMIT 1
        """,
        'population': """
            SELECT ?population WHERE {{
              wd:{qid} wdt:P1082 ?population.
            }}
            ORDER BY DESC(?population)
            LIMIT 1
        """
    }

    for pattern, query_type in patterns.items():
        match = re.search(pattern, question)
        if match:
            entity_name = match.group(1).strip()
            qid = get_wikidata_id(entity_name)
            if not qid:
                return f"Could not find Wikidata entity for '{entity_name}'."

            sparql = sparql_templates[query_type].format(qid=qid)
            headers = {
                "Accept": "application/json",
                "User-Agent": "MyWikidataBot/1.0 (contact@example.com)"  
            }
            response = requests.get(endpoint, params={"query": sparql}, headers=headers)

            if response.status_code != 200:
                return f"SPARQL query failed with status {response.status_code}."

            bindings = response.json()["results"]["bindings"]
            if not bindings:
                return "No data found."

            if query_type == 'age':
                dob_str = bindings[0]["dob"]["value"]
                dob = datetime.strptime(dob_str[:10], "%Y-%m-%d")
                today = datetime.today()
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                return str(age)

            elif query_type == 'population':
                return bindings[0]["population"]["value"]

    return "Sorry, I don't know the answer to that question."

if __name__ == '__main__':
    assert '63' == ask('how old is Tom Cruise')
    assert '67' == ask('what age is Madonna?')
    assert '8799728' == ask('what is the population of London')
    #assert '8804190' == ask('what is the population of New York?')
    population = ask('what is the population of New York?')
    print('Population of New York:', population)   
    print('All assertions passed')