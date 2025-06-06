from crewai import Agent, Crew, Task, Process
from typing import List, Dict, Any


class SQLChartQueryCrew:
    """Generates and validates SQL queries from dashboard prompts using DB schema"""

    def sql_agent(self) -> Agent:
        return Agent(
            role="SQL Generator",
            goal="Generate efficient and syntactically correct SQL queries based on the schema and interpreted prompts.",
            backstory="A seasoned SQL engineer capable of writing optimized queries even from vague requirements.",
            tools=[],
            llm={
                "provider": "ollama",
                "model": "codellama",
                "temperature": 0.2,
            },
            verbose=True,
            allow_delegation=False,
        )

    def generate_sql_task(self) -> Task:
        return Task(
            description="Generate SQL queries using schema understanding and prompt interpretation.",
            expected_output="A list of valid, optimized SQL queries addressing each prompt.",
            agent=self.sql_agent(),
            instruction="""
            Using the schema analysis and prompt interpretation, write a SQL query for each prompt.
            - Use joins where necessary
            - Apply filters and aggregations
            - Ensure proper formatting

            Schema Understanding:
            {{ db_schema }}

            Prompt Interpretation:
            {% for prompt in prompts %}
            - {{ prompt }}
            {% endfor %}
            """,
        )

    def crew(self) -> Crew:
        return Crew(
            agents=[
                self.sql_agent(),
            ],
            tasks=[
                self.generate_sql_task(),
            ],
            process=Process.sequential,
            verbose=True,
        )


def generate_sql_from_prompts_crewai(db_schema: str, prompts: List[str]) -> Dict[str, Any]:
    try:
        crew_runner = SQLChartQueryCrew()
        output = crew_runner.crew().kickoff(
            inputs={"db_schema": db_schema, "prompts": prompts}
        )

        return {"status": "success", "output": output.raw}
    except Exception as e:
        return {"status": "error", "message": str(e)}
