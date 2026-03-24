from app.tools.base import BaseTool
from app.db.connection import get_connection


class GetPortfolioTool(BaseTool):
    name = "get_portfolio"

    def run(self, user_id: str):
        """
        Fetch portfolio data for a given user from Postgres.
        """

        conn = get_connection()
        cursor = conn.cursor()

        try:
            query = """
                SELECT asset, sector, value
                FROM portfolio
                WHERE user_id = %s
            """
            cursor.execute(query, (user_id,))

            rows = cursor.fetchall()

            # Transform into structured output
            portfolio = [
                {
                    "asset": row[0],
                    "sector": row[1],
                    "value": float(row[2]),
                }
                for row in rows
            ]

            return portfolio

        finally:
            cursor.close()
            conn.close()
