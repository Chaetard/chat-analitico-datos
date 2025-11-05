import vertexai
from vertexai.generative_models import GenerativeModel
import logging
import re

logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, project_id: str, location: str):
        self.project_id = project_id
        self.location = location
        
        # Inicializar Vertex AI con la versión actual
        vertexai.init(project=project_id, location=location)
        
        # Usar modelo actualizado (gemini-1.5-flash es más estable)
        self.model = GenerativeModel("gemini-2.5-flash")
        logger.info(f"✅ Gemini Service inicializado - Proyecto: {project_id}")

    def generar_consulta_sql(self, pregunta_usuario: str) -> str:
        """
        Genera una consulta SQL basada en la pregunta del usuario
        """
        esquema_tabla = """
        Tienes una tabla en BigQuery llamada `centhropybi.prediccion_demanda_raw.fct_sales` con las siguientes columnas:

        Marca: STRING (La marca del producto)
        Articulo: STRING (El nombre del articulo)
        Descripcion: STRING (La descripción del articulo)
        F_Emision: DATE (La fecha de emisión de la venta)
        Cant_Vendida: INTEGER (La cantidad vendida del articulo)
        Importe: NUMERIC (El importe de la venta antes de impuestos)
        Impuesto: NUMERIC (El impuesto aplicado a la venta)
        Total: NUMERIC (El total de la venta, probablemente Importe + Impuesto)
        """

        prompt = f"""
        Eres un analista de datos experto en SQL para Google BigQuery.
        Tu tarea es generar UNA SOLA consulta SQL válida basándote en el siguiente esquema de base de datos y en la pregunta del usuario.

        ESQUEMA DE LA BASE DE DATOS:
        {esquema_tabla}

        INSTRUCCIONES ESPECÍFICAS:

        - Genera SOLO el código SQL, sin explicaciones antes o después.
        - Usa las funciones de BigQuery estándar.
        - USA SIEMPRE el nombre completo de la tabla: `centhropybi.prediccion_demanda_raw.fct_sales`
        - Para filtrar por el último mes, usa: F_Emision >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 MONTH)
        - Ordena los resultados por ventas totales descendentes cuando sea apropiado.

        PREGUNTA DEL USUARIO: {pregunta_usuario}

        SQL:
        """

        try:
            response = self.model.generate_content(prompt)
            consulta_sql = response.text.strip()
            
            # Limpieza robusta del código SQL
            consulta_sql = self._limpiar_sql(consulta_sql)
            logger.debug(f"Consulta SQL generada: {consulta_sql}")
            
            return consulta_sql
            
        except Exception as e:
            logger.error(f"Error generando consulta SQL: {e}")
            raise

    def analizar_resultados(self, resultados: list) -> str:
        """
        Analiza los resultados de BigQuery y genera insights
        """
        if not resultados:
            return "No se obtuvieron resultados para analizar."

        try:
            resultados_str = str(resultados)
            
            prompt_analisis = f"""
            Aquí están los resultados de una consulta de BigQuery sobre ventas: {resultados_str}
            
            Analiza estos datos y proporciona un resumen ejecutivo en español, destacando:
            1. Los hallazgos principales
            2. Insights interesantes sobre los datos
            3. Recomendaciones basadas en los datos (si aplica)
            
            Responde como un analista de negocios profesional en 3-4 oraciones.
            Mantén un lenguaje claro y conciso, pero igual trata de ser descriptivo y detallado. ya que lo mas probable es que el usuario no sea tecnico. si ves la posibilidad, usa ejemplos para entender.
            """

            response = self.model.generate_content(prompt_analisis)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error analizando resultados: {e}")
            return "No se pudo generar el análisis de los resultados."

    def _limpiar_sql(self, sql: str) -> str:
        """
        Limpia el SQL removiendo marcadores de código
        """
        # Remover ```sql ... ```
        if sql.startswith("```sql"):
            sql = sql[6:]
        if sql.endswith("```"):
            sql = sql[:-3]
            
        # Remover ``` ... ```
        if sql.startswith("```"):
            sql = sql[3:]
        if sql.endswith("```"):
            sql = sql[:-3]
            
        return sql.strip()