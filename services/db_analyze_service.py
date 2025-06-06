import time
import pandas as pd
from sqlalchemy import create_engine, inspect, text
from ollama import chat
from sqlalchemy.exc import SQLAlchemyError
from concurrent.futures import ThreadPoolExecutor, as_completed


def analyze_database_with_summary(connection_url: str) -> dict:
    """
    Analyzes the database and returns a summary with table schemas, relationships, and statistics.

    Parameters:
        connection_url (str): SQLAlchemy-compatible DB connection URL

    Returns:
        dict: Summary containing table names, column info (names & types), row counts,
              relationships, total tables, total rows, and time taken.
    """
    summary = {"tables": [], "total_tables": 0, "total_rows": 0}

    try:
        engine = create_engine(connection_url)
        inspector = inspect(engine)

        for table_name in inspector.get_table_names():
            with engine.connect() as conn:
                # Row count query
                count_query = (
                    f"SELECT COUNT(*) FROM `{table_name}`"
                    if "mysql" in connection_url
                    else f'SELECT COUNT(*) FROM "{table_name}"'
                )
                result = conn.execute(text(count_query))
                row_count = result.scalar()

                # Columns with data types
                columns_info = inspector.get_columns(table_name)
                columns = [
                    {"name": col["name"], "type": str(col["type"])}
                    for col in columns_info
                ]

                relationships_list = []

                # Foreign key relationships
                foreign_keys = inspector.get_foreign_keys(table_name)
                for fk in foreign_keys:
                    relationships_list.append(
                        {
                            "table": table_name,
                            "column": fk["constrained_columns"],
                            "referred_table": fk["referred_table"],
                            "referred_column": fk["referred_columns"],
                        }
                    )

                # Append table info
                summary["tables"].append(
                    {
                        "table_name": table_name,
                        "columns": columns,
                        "row_count": row_count,
                        "relationships": relationships_list,
                    }
                )
                summary["total_rows"] += row_count

        summary["total_tables"] = len(summary["tables"])

        return summary

    except SQLAlchemyError as e:
        raise


def extract_table_samples(engine, table_name, sample_rows=100):
    # Use backticks to escape table names with special characters
    safe_table_name = f"`{table_name}`"
    query = f"SELECT * FROM {safe_table_name} LIMIT {sample_rows}"
    df = pd.read_sql(query, engine)
    return df


def generate_prompt(table_name, df):
    schema = "\n".join(
        [f"- {col} ({dtype})" for col, dtype in zip(df.columns, df.dtypes)]
    )
    prompt = f"""
        You are a business analyst. Given the following table sample from a database, provide:
        1. 3 business insights
        2. Recommended chart types (bar, line, pie, etc.)
        3. Any KPIs or anomalies you detect

        Table: {table_name}
        Schema:
        {schema}

        Sample Data (first few rows):
        {df.head(5).to_markdown()}
        """
    return prompt.strip()


def analyze_table(table, engine):
    table_result = {"table": table, "insights": None, "error": None}

    try:
        df = extract_table_samples(engine, table)
        if df is not None and not df.empty:
            prompt = generate_prompt(table, df)
            response = chat(
                model="deepseek-r1:1.5b",
                messages=[{"role": "user", "content": prompt}],
            )
            table_result["insights"] = response["message"]["content"]
        else:
            table_result["error"] = "Empty or unreadable table sample."
    except Exception as e:
        table_result["error"] = f"Processing error: {str(e)}"

    return table_result


def analyze_database_with_insights(connection_url: str, max_workers: int = 8) -> dict:
    results = {"tables": [], "elapsed_time_seconds": 0, "error": None}

    try:
        engine = create_engine(connection_url)
        inspector = inspect(engine)
        all_tables = inspector.get_table_names()

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {
                executor.submit(analyze_table, table, engine): table
                for table in all_tables
            }

            for future in as_completed(futures):
                result = future.result()
                results["tables"].append(result)

        results["elapsed_time_seconds"] = round(time.time() - start_time, 2)
        return results

    except SQLAlchemyError as e:
        results["error"] = str(e)
        return results
