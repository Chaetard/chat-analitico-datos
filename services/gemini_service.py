import vertexai
from vertexai.preview.generative_models import GenerativeModel
import re # <-- Importa la librería de expresiones regulares

vertexai.init(project="cliente-test-prod", location="us-central1")
model = GenerativeModel("gemini-2.5-flash") # Usar un modelo estable es buena idea

def limpiar_sql(texto_gemini: str) -> str:
   
    # Busca el contenido dentro de ```sql ... ``` o ``` ... ```
    match = re.search(r"```(sql)?\s*(.*?)\s*```", texto_gemini, re.DOTALL)
    if match:
        # Si encuentra un bloque de código, devuelve el contenido limpio
        return match.group(2).strip()
    else:
        # Si no hay bloque de código, asume que la respuesta ya es SQL puro
        return texto_gemini.strip()

def generar_sql_y_analisis(pregunta_usuario):
    esquema_tabla = """
    Tabla: cliente-test-prod.test_bigquery.stg_ventas
    Columnas:
    - Marca (STRING)
    - Articulo (STRING)
    - Descripcion (STRING)
    - F_Emision (DATE)
    - Cant_Vendida (INTEGER)
    - Importe (NUMERIC)
    - Impuesto (NUMERIC)
    - Total (NUMERIC)
    """

    prompt_sql = f"""
    Eres un analista de datos experto en SQL para BigQuery.
    Genera una única consulta SQL basada en el siguiente esquema.
    Tu respuesta DEBE contener únicamente el código SQL, sin explicaciones ni formato adicional.
    Esquema:
    {esquema_tabla}
    Pregunta del usuario: {pregunta_usuario}
    SQL:
    """

    response = model.generate_content(prompt_sql)
    

    sql_generado = limpiar_sql(response.text)

    def analizar(resultados):
        # ... (el resto de la función de análisis no cambia)
        prompt_analisis = f"""
        Resultados de una consulta SQL: {resultados}
        Analiza brevemente en español qué significan los resultados, NO UTILICES CARACTERES ESPECIALES O RAROS, SIMPLEMENTE UNA CONCLUSION EN ESPAÑOL.
        """
        analisis = model.generate_content(prompt_analisis)
        return analisis.text

    return {"sql": sql_generado, "analisis": analizar}
