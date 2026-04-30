# python-ai-wikidata

Answers English questions using SPARQL queries against Wikidata.

## Running

To run, make sure the ANTHROPIC_API_KEY environment variable is set
appropriately, install dependencies, and execute the Python code:

```bash
export ANTHROPIC_API_KEY=sk-ant-api03-94cG...

source venv/bin/activate
pip install -r requirements.txt

python3 query_wikidata_via_claude.py
```

You can ask any question you like by simply including it on the command-line inside double quotes - for example:

```bash
  python3 query_wikidata_via_claude.py "How many cosmetic operations has Madonna had in her life?"
```

## New to Python

### 1. Create the venv (once, when setting up the project)

python3 -m venv venv

### 2. Activate it (every time you open a new terminal)

source venv/bin/activate

### 3. Install packages — they go into the venv, not the system

pip install anthropic

### 4. Run the code normally

python3 query_wikidata_via_claude.py

### 5. When done, deactivate (optional)

deactivate

Once activated, your terminal prompt shows (venv) and python3/pip automatically point to the 'venv' versions.

Sharing your project with others:

The convention is to save your dependencies to a file so others can recreate
the same environment:

```bash
pip freeze > requirements.txt # Save for others.  
pip install -r requirements.txt # Others run this to install everything.
```

The 'venv/' folder itself is never committed to git (it's large and
machine-specific) — requirements.txt is what gets committed instead.
