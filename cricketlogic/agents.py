import dspy
from typing import List, Dict, Any
from cricketlogic.core import CricketDB


class CricketDataRetriever(dspy.Retrieve):
    """Custom retriever for cricket data warehouse."""
    
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
    
    def forward(self, query: str, k: int = 10) -> List[Dict[str, Any]]:
        """Execute a SQL query against the cricket database."""
        db = CricketDB(self.db_path)
        try:
            # For now, we'll assume the query is already a valid SQL query
            # In a more advanced implementation, we would parse natural language to SQL
            results = db.query(query)
            # Convert results to list of dictionaries
            return [{"result": str(row)} for row in results]
        finally:
            db.close()


class CricketQuerySignature(dspy.Signature):
    """Signature for answering cricket queries based on data warehouse."""
    warehouse_info = dspy.InputField(desc="Detailed information about the cricket data warehouse schema and structure")
    query = dspy.InputField(desc="Natural language query about cricket data")
    sql_query = dspy.OutputField(desc="SQL query to execute against the cricket data warehouse, considering match_type, competition, and gender filtering when appropriate")
    answer = dspy.OutputField(desc="Answer to the query based on the data")


class CricketQueryModule(dspy.Module):
    """Module for answering cricket queries using the data warehouse."""
    
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
        self.retriever = CricketDataRetriever(db_path)
        self.generate_answer = dspy.ChainOfThought(CricketQuerySignature)
    
    def forward(self, query: str):
        # Get warehouse information
        db = CricketDB(self.db_path)
        try:
            warehouse_info = db.get_warehouse_info()
        finally:
            db.close()
        
        # Generate SQL query and answer
        response = self.generate_answer(warehouse_info=warehouse_info, query=query)
        
        # Execute the SQL query against the database
        db = CricketDB(self.db_path)
        try:
            sql_results = db.query(response.sql_query)
        finally:
            db.close()
        
        # Format the results into a final answer
        results_str = "\n".join([str(row) for row in sql_results])
        final_answer = f"Query: {query}\nSQL: {response.sql_query}\nResults: {results_str}"
        
        return dspy.Prediction(answer=final_answer)


class ViewCreationSignature(dspy.Signature):
    """Signature for creating new views based on natural language."""
    warehouse_info = dspy.InputField(desc="Detailed information about the cricket data warehouse schema and structure")
    description = dspy.InputField(desc="Natural language description of the view to create, considering match_type, competition, and gender filtering when appropriate")
    view_name = dspy.OutputField(desc="Name for the new view")
    sql_query = dspy.OutputField(desc="SQL query for the new view")


class ViewCreationModule(dspy.Module):
    """Module for creating new views based on natural language descriptions."""
    
    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path
        self.generate_view = dspy.ChainOfThought(ViewCreationSignature)
    
    def forward(self, description: str):
        # Get warehouse information
        db = CricketDB(self.db_path)
        try:
            warehouse_info = db.get_warehouse_info()
        finally:
            db.close()
        
        # Generate view name and SQL query
        response = self.generate_view(warehouse_info=warehouse_info, description=description)
        
        # Validate the SQL query by attempting to create the view
        db = CricketDB(self.db_path)
        try:
            # Try to create the view to validate the SQL
            db.create_custom_view(response.view_name, response.sql_query)
            validation_result = "Valid"
            message = f"Successfully created view '{response.view_name}'"
        except Exception as e:
            validation_result = "Invalid"
            message = f"Failed to create view: {str(e)}"
        finally:
            db.close()
        
        return dspy.Prediction(
            view_name=response.view_name,
            sql_query=response.sql_query,
            validation=validation_result,
            message=message
        )