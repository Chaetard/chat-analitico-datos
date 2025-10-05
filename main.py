from fastapi import FastAPI, HTTPException
from services.gemini_service import generar_sql_y_analisis
from services.bg_service import ejecutar_query
from dotenv import load_dotenv
from pydantic import BaseModel # <-- 1. Importa BaseModel

load_dotenv()

# 2. Define un modelo para el cuerpo de la petición (Request Body)
class ConsultaRequest(BaseModel):
    pregunta: str

app = FastAPI(title="Sistema BI Activo", version="0.1")

# 3. Modifica la función para que acepte el modelo que creaste
@app.post("/consultar")
async def consultar(request: ConsultaRequest): # <-- El parámetro ahora es de tipo ConsultaRequest
    try:
        # 4. Accede al dato usando la notación de punto (request.pregunta)
        consulta_sql = generar_sql_y_analisis(request.pregunta)

        # ... (el resto de la lógica no cambia)
        resultados = ejecutar_query(consulta_sql["sql"])
        analisis = consulta_sql["analisis"](resultados)

        return {
            "sql_generado": consulta_sql["sql"],
            "resultados": resultados,
            "analisis": analisis
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def health_check():
    return {"mensaje": "¡Sistema BI Activo está funcionando correctamente!"}
