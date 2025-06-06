import re
from langgraph.graph import StateGraph
from langchain_ollama import ChatOllama
from typing import TypedDict, List, Dict


# Define the state schema
class SQLAgentState(TypedDict):
    db_schema: str
    prompts: List[str]
    schema_analysis: str
    prompt_interpretation: str
    sql_queries: str
    db_feedback: str


# Initialize the language model
llm = ChatOllama(model="codellama", temperature=0.2)


# Logging utility
def log_step(title: str, content: str):
    print(f"\n===== {title} =====")
    print(content.strip())
    print("====================\n")


# 1. Schema Analyst node
def schema_analyst_node(state: SQLAgentState) -> Dict[str, str]:
    schema = state["db_schema"]
    prompt = (
        "You are a Schema Analyst. Analyze the provided database schema to identify tables, columns, data types, "
        "and relationships. Provide a structured summary that can assist in SQL query generation.\n\n"
        f"Db Schema:\n{schema}"
    )
    result = llm.invoke(prompt)
    log_step("Schema Analysis", result.content)
    return {"schema_analysis": result.content}


# 2. Prompt Interpreter node
def prompt_interpreter_node(state: SQLAgentState) -> Dict[str, str]:
    prompts = state["prompts"]
    prompt = (
        "You are a Prompt Interpreter. Interpret the following dashboard prompts and translate them into SQL-relevant objectives:\n\n"
        + "\n".join(f"- {p}" for p in prompts)
    )
    result = llm.invoke(prompt)
    log_step("Prompt Interpretation", result.content)
    return {"prompt_interpretation": result.content}


# 3. SQL Generator node
def sql_generator_node(state: SQLAgentState) -> Dict[str, str]:
    schema_analysis = state["schema_analysis"]
    prompt_interpretation = state["prompt_interpretation"]
    prompt = (
        "You are an SQL Generator. Based on the schema analysis and prompt interpretations, generate efficient and syntactically correct SQL queries "
        "for each prompt. Ensure the use of appropriate joins, filters, and aggregations.\n\n"
        f"Schema Analysis:\n{schema_analysis}\n\n"
        f"Prompt Interpretation:\n{prompt_interpretation}"
    )
    result = llm.invoke(prompt)
    log_step("Generated SQL Queries", result.content)
    return {"sql_queries": result.content}


# 4. SQL Refiner node
def sql_refiner_node(state: SQLAgentState) -> Dict[str, str]:
    schema_analysis = state["schema_analysis"]
    prompt_interpretation = state["prompt_interpretation"]
    db_feedback = state.get("db_feedback", "")

    prompt = (
        "You are a SQL Debugging Agent. Based on the previous schema analysis, prompt interpretation, and feedback from the database engine, "
        "generate improved SQL queries that fix any errors or improve results.\n\n"
        f"Schema Analysis:\n{schema_analysis}\n\n"
        f"Prompt Interpretation:\n{prompt_interpretation}\n\n"
        f"Database Feedback:\n{db_feedback}"
    )

    result = llm.invoke(prompt)
    log_step("Refined SQL Queries", result.content)
    return {"sql_queries": result.content}


# Build the graph
graph = StateGraph(SQLAgentState)

graph.add_node("SchemaAnalyst", schema_analyst_node)
graph.add_node("PromptInterpreter", prompt_interpreter_node)
graph.add_node("SQLGenerator", sql_generator_node)
graph.add_node("SQLRefiner", sql_refiner_node)

graph.set_entry_point("SchemaAnalyst")
graph.add_edge("SchemaAnalyst", "PromptInterpreter")
graph.add_edge("PromptInterpreter", "SQLGenerator")

# Conditional feedback path
graph.add_conditional_edges(
    "SQLGenerator",
    lambda state: "SQLRefiner" if state.get("db_feedback") else None,
    {
        "SQLRefiner": "SQLRefiner",  # loop again until resolved
    },
)

graph.set_finish_point("SQLGenerator")  # or SQLRefiner if needed


# Compile the graph
app = graph.compile()


def extract_pure_sql_queries(sql_query_with_explanations: str) -> List[str]:
    raw_queries = re.findall(
        r"```(?:sql)?\n(.*?)\n```", sql_query_with_explanations, re.DOTALL
    )
    # Clean up: remove line breaks and redundant spaces
    cleaned_queries = [" ".join(query.split()) for query in raw_queries]
    return cleaned_queries


# Main function to run the workflow
def generate_sql_from_prompts_langchain(
    db_schema: str, db_feedback: str, prompts: List[str]
) -> Dict[str, str]:
    initial_state = {
        "db_schema": db_schema,
        "prompts": prompts,
        "schema_analysis": "",
        "prompt_interpretation": "",
        "sql_queries": "",
        "db_feedback": db_feedback,
    }

    final_state = app.invoke(initial_state)

    # Extract pure SQL queries from the result
    pure_sql_list = extract_pure_sql_queries(final_state["sql_queries"])

    return {
        "schema_analysis": final_state["schema_analysis"],
        "prompt_interpretation": final_state["prompt_interpretation"],
        "sql_queries_analysis": final_state["sql_queries"],
        "pure_sql_queries": pure_sql_list,
    }
