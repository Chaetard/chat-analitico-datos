from vertexai.preview import rag  # ✅ CORRECTO
from google.cloud import aiplatform
import vertexai

class VertexRAGService:
    def __init__(self, project_id, location="us-east4"):
        vertexai.init(project=project_id, location=location)
        self.project_id = project_id
        self.location = location
        self.rag_corpus_name = f"projects/cliente-test-prod/locations/us-east4/ragCorpora/6838716034162098176"  # ⚠️ REEMPLAZA CON TU CORPUS ID REAL
    
    def get_context(self, user_question, top_k=10):
        """Obtiene contexto del RAG con búsqueda mejorada"""
        try:
            response = rag.retrieve(  # ✅ Usa rag.retrieve directamente
                parent=f"projects/{self.project_id}/locations/{self.location}",
                query={"text": user_question},
                rag_corpus=self.rag_corpus_name,
                top_k=top_k
            )
            
            # ESTRATEGIA MEJORADA: Buscar específicamente contexto de esquema
            contextos_esquema = []
            contextos_generales = []
            
            for context in response.contexts:
                texto = context.text.lower()
                # Priorizar contextos que mencionen esquemas, columnas o estructura
                if any(palabra in texto for palabra in ['columna', 'columnas', 'esquema', 'tabla', 'marca', 'articulo', 'f_emision', 'total']):
                    contextos_esquema.append(context.text)
                else:
                    contextos_generales.append(context.text)
            
            # PRIORIDAD: Primero esquema, luego contexto general
            if contextos_esquema:
                contexto_final = "\n\n".join(contextos_esquema + contextos_generales)
                print(f"✅ Encontrados {len(contextos_esquema)} contextos de esquema")
            else:
                contexto_final = "\n\n".join(contextos_generales)
                print(f"⚠️ No se encontraron contextos de esquema específicos")
            
            return contexto_final if contexto_final else None
            
        except Exception as e:
            print(f"❌ Error en RAG: {str(e)}")
            return None

# Inicializar el servicio
rag_service = VertexRAGService(project_id="cliente-test-prod")