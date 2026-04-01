# Knowledge Graph Query with SPARQL and Wikidata

## Overview

This project demonstrates how to query a **knowledge graph** using natural language questions translated into **SPARQL queries** against [Wikidata](https://www.wikidata.org/) — one of the world's largest open knowledge graphs. The notebook covers how knowledge graphs represent entities and their relationships, and how query languages can be used to extract structured information from them.

---

## What is a Knowledge Graph?

A **knowledge graph** is a structured representation of real-world entities (people, places, things) and the relationships between them. Each entity is a **node**, and each relationship is an **edge** connecting two nodes.

For example:
```
[Tom Cruise] ---(born on)---> [July 3, 1962]
[London]     ---(population)---> [8,799,728]
```

Wikidata represents entities using unique IDs (called **QIDs**) and relationships using **property IDs** (called **PIDs**). For instance:
- Tom Cruise → `Q37079`
- "date of birth" property → `P569`
- "population" property → `P1082`

---

## Ways to Create and Query Relationships in a Knowledge Graph

There are several approaches to building and querying knowledge graphs, depending on the tools and database you use:

### 1. Cypher (Neo4j)
**Cypher** is a graph query language used with the **Neo4j** graph database. It uses an intuitive ASCII-art syntax to express nodes and relationships.

```cypher
// Create nodes and a relationship
CREATE (tom:Person {name: "Tom Cruise", born: 1962})
CREATE (movie:Movie {title: "Top Gun"})
CREATE (tom)-[:ACTED_IN]->(movie)

// Query: find movies Tom Cruise acted in
MATCH (p:Person {name: "Tom Cruise"})-[:ACTED_IN]->(m:Movie)
RETURN m.title
```

Cypher is ideal when you are **building your own graph database** and need full control over the schema, nodes, and relationships.

### 2. SPARQL (RDF-based graphs — used in this project)
**SPARQL** is the standard query language for **RDF (Resource Description Framework)** knowledge graphs like Wikidata, DBpedia, and others. Instead of creating your own graph, you query an existing one using structured patterns.

```sparql
# Get the date of birth of Tom Cruise
SELECT ?dob WHERE {
  wd:Q37079 wdt:P569 ?dob.
}
```

SPARQL is ideal when querying **large, open, linked data sources** like Wikidata without needing to host your own database.

### 3. GraphQL
**GraphQL** is commonly used with application-layer APIs (e.g., GitHub's API). While not a graph database query language per se, it allows you to fetch nested, relational data in a flexible way.

```graphql
{
  person(name: "Tom Cruise") {
    age
    movies {
      title
    }
  }
}
```

### 4. Gremlin (Apache TinkerPop)
**Gremlin** is a graph traversal language that works across multiple graph databases (Amazon Neptune, JanusGraph, etc.). It is used to traverse and query graph structures programmatically.

```groovy
g.V().has('name', 'Tom Cruise').out('ACTED_IN').values('title')
```

### Comparison Summary

| Approach | Language | Best For |
|----------|----------|----------|
| Neo4j | Cypher | Building & querying your own graph DB |
| Wikidata / DBpedia | SPARQL | Querying open linked data (used here) |
| API-based graphs | GraphQL | Fetching relational API data |
| TinkerPop / Neptune | Gremlin | Traversal across distributed graph DBs |

---

## This Project: SPARQL + Wikidata

In this notebook, **SPARQL** was chosen because it directly queries **Wikidata's existing knowledge graph** — no need to build or host a graph database. The approach works in two steps:

### Step 1 — Entity Lookup (Name → QID)
Natural language entity names (e.g., `"tom cruise"`) are resolved to Wikidata QIDs using the Wikidata Search API:

```
GET https://www.wikidata.org/w/api.php
    ?action=wbsearchentities
    &search=tom cruise
    &language=en
    &format=json
→ Returns: Q37079
```

### Step 2 — SPARQL Query (QID → Answer)
The QID is injected into a SPARQL query sent to the Wikidata SPARQL endpoint:

```
GET https://query.wikidata.org/sparql
    ?query=SELECT ?dob WHERE { wd:Q37079 wdt:P569 ?dob. }
→ Returns: 1962-07-03T00:00:00Z
```

The result is then parsed (e.g., date of birth → current age in years).

---

## Supported Question Types

| Question Pattern | Wikidata Property | Example |
|-----------------|-------------------|---------|
| `how old is X` | P569 (date of birth) | `how old is Tom Cruise` |
| `what age is X` | P569 (date of birth) | `what age is Madonna?` |
| `what is the population of X` | P1082 (population) | `what is the population of London` |

---

## Requirements

```bash
pip install requests
```

A valid **User-Agent header** is required by Wikimedia's API policy:
```python
headers = {"User-Agent": "MyBot/1.0 (contact@example.com)"}
```

---

## Usage

```python
from knowledge_graph import ask

print(ask("how old is Tom Cruise"))
print(ask("what is the population of London"))
```

---

## Notes

- Wikidata population figures are periodically updated by the community, so population assertions may need updating over time.
- Age calculations account for whether the birthday has occurred yet in the current year.
- The Wikidata SPARQL endpoint requires a `User-Agent` header or it will return a `403` error.

---

## References

- [Wikidata](https://www.wikidata.org/)
- [Wikidata SPARQL Endpoint](https://query.wikidata.org/)
- [Wikidata API Documentation](https://www.wikidata.org/w/api.php)
- [SPARQL 1.1 Specification](https://www.w3.org/TR/sparql11-query/)
- [Neo4j Cypher Documentation](https://neo4j.com/docs/cypher-manual/current/)
