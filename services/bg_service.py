from google.cloud import bigquery
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class BigQueryService:
    def __init__(self, project_id: str):
        self.project_id = project_id
        self.client = bigquery.Client(project=project_id)
        logger.info(f"✅ BigQuery Service inicializado - Proyecto: {project_id}")

    def ejecutar_consulta(self, consulta_sql: str) -> List[Dict[str, Any]]:
        """
        Ejecuta una consulta SQL en BigQuery y retorna los resultados
        """
        try:
            logger.info(f"Ejecutando consulta en BigQuery...")
            
            # Validar consulta básica
            if not consulta_sql or consulta_sql.strip() == "":
                raise ValueError("La consulta SQL está vacía")
                
            # Ejecutar consulta
            query_job = self.client.query(consulta_sql)
            results = query_job.result()
            
            # Convertir a lista de diccionarios
            rows = []
            for row in results:
                row_dict = {}
                for key, value in dict(row).items():
                    # Convertir tipos que no son JSON-serializables
                    if hasattr(value, 'isoformat'):  # Para datetime, date, etc.
                        row_dict[key] = value.isoformat()
                    else:
                        row_dict[key] = value
                rows.append(row_dict)
            
            logger.info(f"Consulta ejecutada exitosamente. Filas: {len(rows)}")
            return rows
            
        except Exception as e:
            logger.error(f"Error ejecutando consulta BigQuery: {e}")
            logger.error(f"Consulta que falló: {consulta_sql}")
            raise

    def probar_conexion(self) -> bool:
        """
        Prueba la conexión a BigQuery
        """
        try:
            # Consulta simple para probar conexión
            query_job = self.client.query("SELECT 1 as test")
            results = query_job.result()
            return True
        except Exception as e:
            logger.error(f"Error probando conexión a BigQuery: {e}")
            return False