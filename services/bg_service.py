from google.cloud import bigquery

client = bigquery.Client(project="cliente-test-prod")

def ejecutar_query(sql):
    query_job = client.query(sql)
    results = query_job.result()
    return [dict(row) for row in results]
