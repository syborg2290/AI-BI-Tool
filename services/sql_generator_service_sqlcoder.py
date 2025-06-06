import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama.llms import OllamaLLM
from sqlalchemy import create_engine, inspect

template = """
You are a strict SQL generator. When given a schema and a user question, you MUST return only a valid SQL statement—no comments, no explanations, no extra output.

Schema: {schema}
User question: {query}

Only return the SQL statement.
Output:
"""

model = OllamaLLM(model="sqlcoder")


def extract_schema(db_url: str) -> str:
    engine = create_engine(db_url)
    inspector = inspect(engine)
    schema = {}

    for table in inspector.get_table_names():
        columns = inspector.get_columns(table)
        schema[table] = [col["name"] for col in columns]

    return json.dumps(schema)


def clean_text(text: str) -> str:

    text = text.strip().replace("<s>", "")

    return text


def generate_sql_service_sc(query: str, db_url: str) -> str:
    schema = extract_schema(db_url)
    prompt = ChatPromptTemplate.from_template(template)
    chain = prompt | model
    result = chain.invoke({"query": query, "schema": schema})
    return clean_text(result)
