# 🎫 Sistema Inteligente de Gestión y Clasificación de Tickets con IA

Este es un proyecto enfocado en la automatización de flujos de trabajo de soporte técnico mediante el uso de Inteligencia Artificial y Bases de Datos en la nube. El sistema permite a los usuarios registrar incidencias técnicas, las cuales son analizadas en tiempo real por un Modelo de Lenguaje de Gran Escala (LLM) para determinar automáticamente su categoría y nivel de prioridad, optimizando los tiempos de respuesta.

## 🚀 Características Clave
- **Clasificación Automatizada:** Integración con la API de Google GenAI para estructurar y clasificar solicitudes de texto libre.
- **Base de Datos en la Nube:** Almacenamiento seguro, persistente y estructurado utilizando PostgreSQL en Supabase.
- **Interfaz Interactiva:** Frontend dinámico desarrollado íntegramente en Python utilizando Streamlit.
- **Filtros Avanzados:** Panel de administración (Dashboard) interactivo enfocado en la analítica para la toma de decisiones.

## 🛠️ Tecnologías Utilizadas
- **Lenguaje:** Python 3
- **Framework Web:** Streamlit
- **Inteligencia Artificial:** Gemini 3 Flash Preview (`google-genai` SDK)
- **Base de Datos:** PostgreSQL (Alojado en Supabase)
- **Manejo de Datos y Conexión:** Pandas, Psycopg2, Pydantic, Python-dotenv

## 📊 Arquitectura de la Base de Datos
El sistema implementa un modelo relacional normalizado con las siguientes entidades principales:
- `usuarios`: Gestión de credenciales y roles (Cliente / Administrador).
- `categorias`: Clasificación maestra del catálogo de servicios.
- `tickets`: Registro principal de incidencias con llaves foráneas y restricciones de integridad.

## 💻 Instrucciones de Instalación Local
1. Clonar el repositorio.
2. Crear un archivo `.env` con las credenciales correspondientes (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `GEMINI_API_KEY`).
3. Instalar dependencias necesarias: `pip install -r requirements.txt`.
4. Ejecutar la aplicación: `python -m streamlit run app.py`.



## 📸 Demostración Visual del Sistema

### Formulario de Registro con Clasificación de IA
![Formulario de Tickets](Captura%20de%20la%20pagina%20(1).png)

### Panel de Control e Historial con Filtros
![Panel de Control](Captura%20de%20la%20pagina(2).png)

