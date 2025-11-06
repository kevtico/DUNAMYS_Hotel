# Sistema de Gestión Hotelera - Dunamys---

# 🏨 Sistema de Gestión Hotelera - Dunamys S.A.

Sistema web para la gestión integral de un hotel desarrollado con Flask y MySQL.

Este es un sistema de gestión hotelera básico desarrollado con **Python**, **Flask** y **MySQL** para administrar las reservas, habitaciones y facturación de un hotel.

## Características

---

- **Gestión de Habitaciones**: Administración de tipos de habitaciones, precios y disponibilidad

- **Sistema de Reservas**: Reservas en línea con búsqueda por fechas y número de huéspedes## 📋 Prerrequisitos

- **Panel de Gestión**: Interfaz administrativa para el personal del hotel

- **Control de Usuarios**: Sistema de roles (Administrador, Gerente, Recepcionista, Limpieza)Antes de empezar, debemos de instalar estas librerias de Python:

- **Check-in/Check-out**: Gestión del estado de las reservas

- **Facturación y Reportes**: Módulos para control financiero* **Python 3.8** o superior

* **pip** (el gestor de paquetes de Python)

## Requisitos* **Un servidor MySQL** instalado y en ejecución



- Python 3.8+---

- MySQL/MariaDB

- pip## 🚀 Guía de Instalación y Ejecución



## InstalaciónDamos por sentado que Git está instalado en el sistema



1. Clonar el repositorio:### 1️⃣ Clonar el Repositorio

```bash

git clone <URL_REPOSITORIO>Abre tu terminal y clona este proyecto:

cd DUNAMYS_Hotel

``````bash

git clone <URL_DEL_REPOSITORIO>

2. Crear entorno virtual e instalar dependencias:cd DUNAMYS_Hotel

```bash```

python -m venv venv

source venv/bin/activate  # En Windows: venv\Scripts\activate---

pip install -r requirements.txt

```### 2️⃣ Configurar la Base de Datos



3. Configurar base de datos:El servicio de **MySQL** debe de estar corriendo. Luego, se crea la base de datos que usará la aplicación.

```bash

mysql -u root -p < gestion_hoteles.sql1. Conectar cliente de MySQL.

```2. Crea la base de datos:



4. Configurar credenciales en `app.py`:```sql

```pythonCREATE DATABASE gestion_hoteles;

db_user = 'root'```

db_password = 'tu_password'

db_host = 'localhost'3. Ejecutar script SQL `gestion_hoteles.sql`

db_name = 'gestion_hoteles'

```---



5. Crear usuario administrador:### 3️⃣ Configurar el Entorno de Python

```bash

python create_admin.pyVamos a crear un **entorno virtual** para instalar las dependencias de forma aislada.

```

Crear el entorno virtual:

6. Ejecutar la aplicación:

```bash```bash

python app.pypython -m venv venv

``````



La aplicación estará disponible en `http://localhost:5001`Activar el entorno virtual:



## Estructura del Proyecto**En Windows (CMD o PowerShell):**



``````bash

DUNAMYS_Hotel/.\venv\Scripts\activate

├── app.py              # Aplicación principal```

├── create_admin.py     # Script para crear usuario admin

├── gestion_hoteles.sql # Script de base de datos**En macOS / Linux:**

├── requirements.txt    # Dependencias

├── static/            # Archivos estáticos (CSS, imágenes)```bash

├── templates/         # Plantillas HTMLsource venv/bin/activate

└── README.md```

```

En caso de éxito la terminal mostrará `(venv)` al inicio.

## Uso

---

### Acceso Cliente

- Ruta: `/`### 4️⃣ Instala las Dependencias

- Búsqueda de disponibilidad

- Realización de reservasCon el entorno activo, instalar todas las librerías necesarias con un solo comando:

- Consulta de reservas

```bash

### Panel de Gestiónpip install -r requirements.txt

- Ruta: `/gestion````

- Login con credenciales de usuario

- Gestión de habitaciones y reservas---

- Administración de usuarios (solo Administrador)

### 5️⃣ Configura la Conexión a la Base de Datos

## Credenciales por Defecto

Abrir el archivo **`app.py`** en el editor de código y modificar la variable `db_password` con la contraseña definida en elservidor MySQL:

Después de ejecutar `create_admin.py`:

- Usuario: `admin````python

- Contraseña: `Admin2025!`# En app.py, buscar esta sección y poner contraseña

db_user = 'root'

## Tecnologíasdb_password = 'password_aqui'

db_host = 'localhost'

- **Backend**: Flask, SQLAlchemydb_name = 'gestion_hoteles'

- **Base de Datos**: MySQL/MariaDB```

- **Frontend**: Bootstrap 5, HTML5, CSS3

- **Autenticación**: Flask-Login---



## Licencia## ▶️ Ejecutar la Aplicación



Proyecto académico - Dunamys S.A.Para iniciar el servidor de desarrollo de Flask solo correo:


```bash
python app.py
```

Abrir navegador web y pegar este socket:

👉 [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 📚 Marco Teórico del Proyecto

Revisar documento del proyecto en proceso, en Google Docs:
[Ver marco teórico del proyecto](https://docs.google.com/document/d/1fbgAonbyKHCFB_DUtclEg1hVZvBZ4U-9tt3Xxhka8Ao/)


