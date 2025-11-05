from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import logging
import traceback
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Vertex AI Analytics API",
    description="API para análisis de datos con Gemini y BigQuery",
    version="1.0.0"
)

# Importar servicios después de configurar logging
from services.bg_service import BigQueryService
from services.gemini_service import GeminiService

# Configuración
project_id = os.getenv('GOOGLE_CLOUD_PROJECT', 'centhropybi')
location = os.getenv('GOOGLE_CLOUD_LOCATION', 'us-central1')

# Inicializar servicios
try:
    gemini_service = GeminiService(project_id, location)
    bigquery_service = BigQueryService(project_id)
    logger.info("✅ Todos los servicios inicializados correctamente")
except Exception as e:
    logger.error(f"❌ Error inicializando servicios: {e}")
    raise

class ConsultaRequest(BaseModel):
    pregunta: str

class HealthResponse(BaseModel):
    status: str
    project_id: str
    location: str

@app.post("/consultar")
async def consultar(request: ConsultaRequest):
    """
    Endpoint principal para consultas analíticas
    """
    try:
        logger.info(f"📨 Pregunta recibida: {request.pregunta}")
        
        # 1. Generar consulta SQL con Gemini
        consulta_sql = gemini_service.generar_consulta_sql(request.pregunta)
        logger.info(f"📊 Consulta SQL generada")
        
        # 2. Ejecutar consulta en BigQuery
        resultados = bigquery_service.ejecutar_consulta(consulta_sql)
        logger.info(f"📄 Resultados obtenidos: {len(resultados)} filas")
        
        # 3. Analizar resultados con Gemini
        if resultados:
            analisis = gemini_service.analizar_resultados(resultados)
            logger.info("📝 Análisis generado")
        else:
            analisis = "No se encontraron datos para analizar"
        
        return {
            "consulta_sql": consulta_sql,
            "resultados": resultados,
            "analisis": analisis,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"🔥 Error en /consultar: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(
            status_code=500, 
            detail=f"Error procesando consulta: {str(e)}"
        )

@app.get("/")
async def root():
    return {
        "message": "Vertex AI Analytics API", 
        "version": "1.0.0",
        "endpoints": ["/consultar", "/health", "/docs"]
    }

@app.get("/health", response_model=HealthResponse)
async def health():
    """Endpoint de salud del sistema"""
    return HealthResponse(
        status="healthy",
        project_id=project_id,
        location=location
    )

@app.get("/info")
async def info():
    """Información del sistema"""
    return {
        "project_id": project_id,
        "location": location,
        "services": {
            "vertex_ai": "active",
            "bigquery": "active",
            "gemini": "active"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )