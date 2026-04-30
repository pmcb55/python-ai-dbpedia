#
# Author: Pat McBennett (using Claude Code)
# Email: pat.mcbennett@gmail.com
#
# Initially I wanted everything to run locally in Ollama (I tried with
# llama3.2:3b and deepseek-r1:32b (qwen2.5:72b required more memory than the
# 32GB on my laptop!)), but the resulting SPARQL queries were absolutely
# atrocious (e.g., extremely basic syntax errors, hallucinated properties,
# invented custom functions, etc.)!
#
# The results with online Claude Code however worked very well.
#
# REQUIRED BEFORE RUNNING:
#   export ANTHROPIC_API_KEY=sk-ant-api03-94cG...
#
# TO CONFIRM TESTS PASS:
#   python3 query_wikidata_via_claude.py 
#
# TO ASK ANY QUESTION (with an integer answer):
#   python3 query_wikidata_via_claude.py "How many cosmetic operations has Madonna had in her life?"
#
import os
import sys
import requests
import json

import anthropic

SPARQL_ENDPOINT_SELECT = "https://query.wikidata.org/sparql"

def generate_sparql_wikidata(question: str) -> str:
    """
    Generates a SPARQL SELECT query from an English question using Anthropic
    Claude, and tailored specifically for Wikidata.
    """
    client = anthropic.Anthropic()

    #
    # On one test run, Claude created this SPARQL query for 'How old is...',
    # which generates a float and not an integer!
    #
    # PREFIX wd: <http://www.wikidata.org/entity/> 
    # PREFIX wdt: <http://www.wikidata.org/prop/direct/> 
    # PREFIX xsd: <http://www.w3.org/2001/XMLSchema#> 
    #
    # SELECT ?answer WHERE { 
    #   wd:Q37079 wdt:P569 ?birthDate . 
    #   BIND(FLOOR((NOW() - ?birthDate) / 365.2425) AS ?answer) 
    # }
    #
    # ANSWER: 63.0
    #
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        system=(
            "You are an expert SPARQL generator. "
            "Given an English question (where the answer is always just a single integer value, rounding if necessary - use '?answer' as the output variable name), attempt to output a SPARQL SELECT query for Wikidata. "
            "Always respond with a JSON object with exactly one of these shapes:\n"                                                               
            '  {"query": "<valid SPARQL SELECT query>"}\n'                                                                                        
            '  {"error": "<one sentence reason why no query is possible>"}\n'                                                                     
            "Never output anything else."

            # I assume the question about 'New York' was a 'trick question'(!)
            # - but handled at least somewhat generically here!
            "If a named place can be both a region or state and a city, assume the city."
            
            # Wikidata's SPARQL service doesn't require explicit PREFIX
            # clauses for well-known prefixes (and Claude doesn't produce them
            # by default), but best to produce them anyway so that the query
            # is cut-and-paste-able, and always fully valid SPARQL.
            "Include PREFIX clauses for any prefixes you use."
        ),
        messages=[{"role": "user", "content": question}],
        #
        # Provide strictly structured output to allow Claude explain why an
        # answer can't be generated, rather than it attempting to explain in
        # the query response itself.
        #
        # Try these commands to see it in action:
        #   python3 query_wikidata_via_claude.py "How many cosmetic operations has Madonna had in her life?"
        #
        output_config={                                                                                                                           
            "format": {                                                                                                                           
                "type": "json_schema",
                "schema": {                                                                                                                       
                    "type": "object",                                                                                                             
                    "properties": {
                        "query": {"type": "string"},                                                                                              
                        "error": {"type": "string"}
                    },
                    "additionalProperties": False
                }
            }
        }
    )

    data = json.loads(next(b.text for b in response.content if b.type == "text"))
    if "error" in data:
        raise ValueError(f"Could not generate SPARQL query: {data['error']}")       
    return data["query"]


def run_sparql(sparql_endpoint, query):
    """
    Runs the specified SPARQL query against the specified SPARQL endpoint .
    """
    headers = {
        "Accept": "application/sparql-results+json",
        "User-Agent": "KgGuys_Test/1.0 (Linux x86_64; Python requests)"
    }

    response = requests.get(
        sparql_endpoint,
        params={"query": query},
        headers=headers
    )

    #
    # Handle potential errors from Wikidata (unfortunately quite common!)
    # somewhat more gracefully than just blowing up.
    #
    if response.status_code == 502:
        # Could consider automatic retry logic in this case...
        raise Exception(f"Endpoint [{sparql_endpoint}] is temporarily unavailable (502 Bad Gateway). Please try again in a few moments.")
    if response.status_code == 429:
        raise Exception(f"Endpoint [{sparql_endpoint}] rate limit exceeded (429 Too Many Requests). Please wait before retrying.")
    if response.status_code != 200:
        raise Exception(f"Endpoint [{sparql_endpoint}] returned an unexpected error (HTTP {response.status_code}).")

    answer_json = response.json()
    bindings = answer_json["results"]["bindings"]
    return "No query results!" if len(bindings) == 0 else bindings[0]["answer"]["value"]


def ask(question: str, endpoint: str = 'https://query.wikidata.org/sparql'):
    # please complete this method however you wish
    print(f"Question: {question}")

    sparql_query = generate_sparql_wikidata(question)
    print(f"Generated SPARQL query:\n{sparql_query}\n")

    answer = run_sparql(endpoint, sparql_query)
    print(f"ANSWER: {answer}\n")
    return answer

if not os.environ.get("ANTHROPIC_API_KEY", "").strip():
    sys.exit("Error: ANTHROPIC_API_KEY must be set so that we can ask Claude to convert your question into a SPARQL query.\nRun: export ANTHROPIC_API_KEY=<Your-API-Key>")

if __name__ == '__main__':
    # Extension to allow us easily run any question directly from the command line.
    if len(sys.argv) == 2:
        try:
            ask(" ".join(sys.argv[1:]))
        except ValueError as e:
            # Display the reason Claude can't generate a query without stack noise.
            print(e)
            sys.exit(1)
        sys.exit(0)

    assert '63' == ask('how old is Tom Cruise')
    assert '67' == ask('what age is Madonna?')
    assert '8799728' == ask('what is the population of London')
    assert '8804190' == ask('what is the population of New York?')
    print('All assertions passed')
