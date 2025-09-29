from google.cloud import bigquery
import vertexai
from vertexai.preview.generative_models import GenerativeModel, Part

#SE CINFIGURA EL ENOTORNO SEÑALANDO EL PROYECTO Y LA UBICACION

#para que el script funsione es necesario tener configurada la variable de entorno GOOGLE_APPLICATION_CREDENTIALS
# o en su caso inciar CLI descargandolo: winget install Google.CloudSDK
# y para autenticarse usar: gcloud auth application-default login

project_id = "cliente-test-prod"
vertexai.init(project=project_id, location="us-central1")
bigquery_client = bigquery.Client(project=project_id)

# CONFIGURA EL MODELO GEMINI 
model = GenerativeModel("gemini-2.5-flash")

# DEFINOIR EL PREPROPT SEÑALANADO LA TABLA EXISTENTE Y DE QYE DATA SET DEL BIG QUERY TOMARA LOS DATOS
esquema_tabla = """
Tienes una tabla en BigQuery llamada `cliente-test-prod.test_bigquery.stg_ventas` con las siguientes columnas:
- `Marca`: STRING (La marca del producto)
- `Artículo`: STRING (El nombre del artículo)
- `Descripcion`: STRING (La descripción del artículo)
- `F_Emision`: DATE (La fecha de emisión de la venta)
- `Cant_Vendida`: INTEGER (La cantidad vendida del artículo)
- `Importe`: NUMERIC (El importe de la venta antes de impuestos)
- `Impuesto`: NUMERIC (El impuesto aplicado a la venta)
- `Total`: NUMERIC (El total de la venta, probablemente Importe + Impuesto)
"""

# PREGUNTA PRINCIPAL
pregunta_usuario = "¿Cuáles son las 3 marcas con mayores ventas totales en el último mes?"

# PREGUNTA COMPLETA ESTRUCTURADA PARA EL MODELO
prompt = f"""
Eres un analista de datos experto en SQL para Google BigQuery.
Tu tarea es generar UNA SOLA consulta SQL válida basándete en el siguiente esquema de base de datos y en la pregunta del usuario.

ESQUEMA DE LA BASE DE DATOS:
{esquema_tabla}

INSTRUCCIONES ESPECÍFICAS:
1. **Genera SOLO el código SQL**, sin explicaciones antes o después.
2. Usa las funciones de BigQuery estándar.
3. **USA SIEMPRE el nombre completo de la tabla: `cliente-test-prod.test_bigquery.stg_ventas`**
4. Para filtrar por el último mes, usa: F_Emision >= DATE_SUB(CURRENT_DATE(), INTERVAL 1 MONTH)
5. Ordena los resultados por ventas totales descendentes.

PREGUNTA DEL USUARIO: {pregunta_usuario}

SQL:
"""

# SE HACE EL PROSEO DE CONSULTA LLAMANDO A LA API DE GEMINI
print("Generando consulta SQL con Gemini...")
response = model.generate_content(prompt)
consulta_sql = response.text.strip()

# Limpieza básica: remover marcadores de código si los hay
if consulta_sql.startswith("```sql"):
    consulta_sql = consulta_sql[6:-3].strip()
elif consulta_sql.startswith("```"):
    consulta_sql = consulta_sql[3:-3].strip()

print("Consulta SQL generada:\n", consulta_sql)

# SE EJECUTA LA CONSULTA EN BIGQUERY
print("\nEjecutando consulta en BigQuery...")
try:
    query_job = bigquery_client.query(consulta_sql)
    results = query_job.result()
    
    # Convertir los resultados a una lista de diccionarios para poder iterarlos múltiples veces
    rows_list = [dict(row) for row in results]
    
    # MUESTREO DE RESULTADOS DE LA CONSULTA
    print("\n--- Resultados de la Consulta ---")
    for row in rows_list:
        print(row)
    
    # EL GEMINI ANALISA LOS RESULTADOS
    if rows_list:
      
        resultados_para_analizar = [str(row) for row in rows_list]
        
        prompt_analisis = f"""
        Aquí están los resultados de una consulta de BigQuery sobre ventas por marca: {resultados_para_analizar}
        
        Analiza estos datos y proporciona un resumen ejecutivo en español, destacando:
        1. ¿Qué marca tuvo las mayores ventas?
        2. ¿Hay diferencias significativas entre marcas?
        3. Un insight interesante sobre los datos.
        
        Responde como un analista de negocios profesional en 3-4 oraciones.
        """
        analisis = model.generate_content(prompt_analisis)
        print("\n--- Análisis de Gemini ---")
        print(analisis.text)
    else:
        print("No se obtuvieron resultados para analizar.")
        
except Exception as e:
    print(f"Error al ejecutar la consulta: {e}")
    print("Consulta que falló:", consulta_sql)


