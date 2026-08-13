import streamlit as st
import psycopg2
import psycopg2.extras
import pandas as pd
import os
import json
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv

import utils.transport
import utils.session
# Cargar las variables de entorno desde el archivo .env
load_dotenv()

# ==========================================
# CONFIGURACIÓN DE PÁGINA Y BD
# ==========================================
st.set_page_config(page_title="Sistema de Soporte con IA", page_icon="🎫", layout="wide")

# Obtener credenciales seguras del archivo .env
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASSWORD")

@st.cache_resource
def init_connection():
    """Inicializa y cachea la conexión a PostgreSQL (Supabase)."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

try:
    conn = init_connection()
except Exception as e:
    st.error(f"⚠️ Error de conexión a Supabase: {e}")
    st.stop()

# ==========================================
# MODELOS E IA (Lógica Backend)
# ==========================================
class ClasificacionTicket(BaseModel):
    categoria: str = Field(description="Uno de: 'Soporte Técnico', 'Facturación', 'Accesos'")
    prioridad: str = Field(description="Uno de: 'Baja', 'Media', 'Alta'")

def clasificar_ticket_ia(titulo: str, descripcion: str) -> dict:
    """Clasifica el ticket usando Gemini 2.5 Flash."""
    client = genai.Client() # Toma automáticamente GEMINI_API_KEY del entorno
    instrucciones = (
        "Analiza el ticket y clasifícalo. Devuelve estrictamente un JSON con "
        "'categoria' ('Soporte Técnico', 'Facturación', 'Accesos') y "
        "'prioridad' ('Baja', 'Media', 'Alta'). Sin markdown, solo texto plano."
    )
    prompt = f"Título: {titulo}\nDescripción: {descripcion}"
    
    respuesta = client.models.generate_content(
        model='gemini-3-flash-preview',
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=instrucciones,
            response_mime_type="application/json",
            response_schema=ClasificacionTicket,
            temperature=0.0
        )
    )
    return json.loads(respuesta.text)

MAPEO_CATEGORIAS = {
    'Soporte Técnico': 1,
    'Facturación': 2,
    'Accesos': 3
}

# ==========================================
# INTERFAZ DE USUARIO (BARRA LATERAL)
# ==========================================
st.sidebar.title("🎫 Gestión de Tickets")
st.sidebar.markdown("---")
menu = st.sidebar.radio("Navegación", ["Crear Ticket", "Panel de Reclutador (Dashboard)"])

# ==========================================
# VISTA 1: CREAR TICKET
# ==========================================
if menu == "Crear Ticket":
    st.title("Abrir Nuevo Ticket de Soporte")
    st.write("Describe tu problema y nuestra IA lo enrutará automáticamente con la prioridad adecuada.")
    
    # Traer usuarios con RealDictCursor para mantener compatibilidad de diccionarios
    with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cursor:
        cursor.execute("SELECT id, nombre, rol FROM usuarios")
        usuarios_db = cursor.fetchall()
        opciones_usuarios = {f"{u['nombre']} ({u['rol']})": u['id'] for u in usuarios_db}

    with st.form("form_ticket", clear_on_submit=True):
        usuario_seleccionado = st.selectbox("Selecciona tu Usuario:", options=list(opciones_usuarios.keys()))
        titulo = st.text_input("Título del problema", max_chars=150)
        descripcion = st.text_area("Descripción detallada")
        
        submit = st.form_submit_button("Enviar Ticket", type="primary")
        
        if submit:
            if not titulo or not descripcion:
                st.warning("Por favor, completa el título y la descripción.")
            else:
                with st.spinner("Analizando y clasificando tu solicitud con IA..."):
                    try:
                        # 1. Llamada a la IA
                        clasificacion = clasificar_ticket_ia(titulo, descripcion)
                        cat_nombre = clasificacion.get("categoria", "Soporte Técnico")
                        prioridad = clasificacion.get("prioridad", "Media")
                        
                        usuario_id = opciones_usuarios[usuario_seleccionado]
                        categoria_id = MAPEO_CATEGORIAS.get(cat_nombre, 1)
                        
                        # 2. Guardado en Base de Datos PostgreSQL
                        with conn.cursor() as cursor:
                            sql = """INSERT INTO tickets 
                                     (usuario_id, titulo, descripcion, categoria_id, prioridad) 
                                     VALUES (%s, %s, %s, %s, %s)"""
                            cursor.execute(sql, (usuario_id, titulo, descripcion, categoria_id, prioridad))
                        conn.commit() # Asegura que se guarden los cambios en Supabase
                        
                        st.success(f"✅ ¡Ticket registrado con éxito!")
                        st.info(f"🤖 **Diagnóstico de IA:** Asignado a **{cat_nombre}** con prioridad **{prioridad}**.")
                        
                    except Exception as e:
                        st.error(f"Hubo un error al procesar el ticket: {e}")

# ==========================================
# VISTA 2: PANEL DE RECLUTADOR (DASHBOARD)
# ==========================================
elif menu == "Panel de Reclutador (Dashboard)":
    st.title("📊 Panel de Control de Tickets")
    
    query = """
        SELECT 
            t.id AS "ID Ticket",
            u.nombre AS "Solicitante",
            t.titulo AS "Título",
            c.nombre_categoria AS "Categoría",
            t.prioridad AS "Prioridad",
            t.estado AS "Estado",
            (t.fecha_creacion AT TIME ZONE 'UTC' AT TIME ZONE 'America/Lima') AS "Fecha"
        FROM tickets t
        JOIN usuarios u ON t.usuario_id = u.id
        JOIN categorias c ON t.categoria_id = c.id
        ORDER BY t.fecha_creacion DESC
    """
    # Usar el motor de conexión nativo compatible con pandas
    df = pd.read_sql(query, conn)
    
    if df.empty:
        st.info("No hay tickets registrados en el sistema.")
    else:
        col1, col2 = st.columns(2)
        
        with col1:
            estados_unicos = df['Estado'].unique().tolist()
            filtro_estado = st.multiselect("Filtrar por Estado:", estados_unicos, default=estados_unicos)
            
        with col2:
            prioridades_unicas = df['Prioridad'].unique().tolist()
            filtro_prioridad = st.multiselect("Filtrar por Prioridad:", prioridades_unicas, default=prioridades_unicas)
            
        df_filtrado = df[
            (df['Estado'].isin(filtro_estado)) & 
            (df['Prioridad'].isin(filtro_prioridad))
        ]
        
        st.write(f"Mostrando {len(df_filtrado)} tickets:")
        st.dataframe(
            df_filtrado, 
            use_container_width=True,
            hide_index=True,
            column_config={
                "Fecha": st.column_config.DatetimeColumn("Fecha de Creación", format="D MMM YYYY, h:mm a"),
            }
        )
