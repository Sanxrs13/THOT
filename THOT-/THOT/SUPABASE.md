# Configurar Supabase

1. Instala las dependencias ejecutando `pip install -r requirements.txt`.
2. En Supabase, abre SQL Editor y ejecuta el contenido de `supabase_schema.sql`.
3. Copia `.env.example` como `.env` y completa `SUPABASE_URL` y `SUPABASE_SECRET_KEY` con los datos del proyecto. También acepta la variable antigua `SUPABASE_SERVICE_ROLE_KEY`.
4. Ejecuta `python migrar_a_supabase.py` para copiar el `datos.json` actual a la base de datos.
5. Inicia el sistema con `python Servidor.py` o `python Main.py`.

Cuando existen las dos variables de Supabase, la aplicación guarda y carga los datos desde la tabla `thot_state`. Si faltan, conserva el almacenamiento local en `datos.json`.

La clave secreta del servidor solo debe estar en `.env` en el servidor; no debe colocarse en HTML, JavaScript, repositorios públicos ni compartirse. La tabla guarda el estado serializado completo del sistema en una fila JSONB.
