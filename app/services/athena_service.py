import time

import boto3


class AthenaQueryError(Exception):
    """Raised when Athena query execution fails."""


class AthenaService:
    def __init__(self, region_name: str):
        self.client = boto3.client("athena", region_name=region_name)

    def execute_query(self, database: str, query: str, output_location: str):
        response = self.client.start_query_execution(
            QueryString=query,
            QueryExecutionContext={"Database": database},
            ResultConfiguration={"OutputLocation": output_location},
        )
        execution_id = response["QueryExecutionId"]

        self._wait_for_query(execution_id)
        rows = self._get_result_rows(execution_id)
        return execution_id, rows

    def _wait_for_query(self, execution_id: str, timeout_seconds: int = 120):
        elapsed = 0
        while elapsed < timeout_seconds:
            status_response = self.client.get_query_execution(QueryExecutionId=execution_id)
            state = status_response["QueryExecution"]["Status"]["State"]

            if state == "SUCCEEDED":
                return

            if state in ("FAILED", "CANCELLED"):
                reason = status_response["QueryExecution"]["Status"].get("StateChangeReason", "Unknown error")
                raise AthenaQueryError(f"Athena query {state.lower()}: {reason}")

            time.sleep(2)
            elapsed += 2

        raise AthenaQueryError("Athena query timed out")

    def _get_result_rows(self, execution_id: str):
        paginator = self.client.get_paginator("get_query_results")
        pages = paginator.paginate(QueryExecutionId=execution_id)

        columns = []
        parsed_rows = []

        for page_number, page in enumerate(pages):
            rows = page.get("ResultSet", {}).get("Rows", [])
            if not rows:
                continue

            for row_index, row in enumerate(rows):
                values = [col.get("VarCharValue") for col in row.get("Data", [])]

                if page_number == 0 and row_index == 0:
                    columns = values
                    continue

                parsed_rows.append(dict(zip(columns, values)))

        return parsed_rows
