Ver marco teorico del proyecto >> https://docs.google.com/document/d/1fbgAonbyKHCFB_DUtclEg1hVZvBZ4U-9tt3Xxhka8Ao/

Sistema de Gestión Hotelera - Dunamys S.A. 🏨
Este es un sistema de gestión hotelera básico desarrollado con Python, Flask y MySQL para administrar las reservas, habitaciones y facturación de un hotel.
📋 Prerrequisitos
Antes de empezar, asegúrate de tener instalado lo siguiente:
Python 3.8 o superior.
pip (el gestor de paquetes de Python).
Un servidor de MySQL instalado y en ejecución.
🚀 Guía de Instalación y Ejecución
Sigue estos pasos para poner en marcha la aplicación en tu máquina local.
1. Clona el Repositorio
Abre tu terminal y clona este proyecto.
git clone <URL_DEL_REPOSITORIO>
cd DUNAMYS_Hotel


2. Configura la Base de Datos
Asegúrate de que tu servicio de MySQL esté corriendo. Luego, crea la base de datos que usará la aplicación.
Conéctate a tu cliente de MySQL.
Crea la base de datos:
CREATE DATABASE gestion_hoteles;


Importa el esquema de tablas que diseñaste para crear todas las tablas necesarias.
3. Configura el Entorno de Python
Vamos a crear un entorno virtual para instalar las dependencias de forma aislada.
Crea el entorno virtual:
python -m venv venv


Activa el entorno virtual:
En Windows (CMD o PowerShell):
.\venv\Scripts\activate


En macOS / Linux:
source venv/bin/activate


Sabrás que funcionó porque tu terminal mostrará (venv) al inicio.
4. Instala las Dependencias
Con el entorno activo, instala todas las librerías necesarias con un solo comando:
pip install -r requirements.txt


5. Configura la Conexión
Abre el archivo app.py en tu editor de código y modifica la variable db_password con la contraseña de tu servidor MySQL.
# En app.py, busca esta sección y pon tu contraseña
db_user = 'root'
db_password = 'tu_contraseña_aqui' 
db_host = 'localhost'
db_name = 'gestion_hoteles'


▶️ Ejecuta la Aplicación
¡Ya está todo listo! Para iniciar el servidor de desarrollo de Flask, ejecuta:
python app.py


Abre tu navegador web y ve a la siguiente dirección:
https://www.google.com/search?q=http://127.0.0.1:5000
