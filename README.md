---
# 🏨 Sistema de Gestión Hotelera - Dunamys S.A.

Este es un sistema de gestión hotelera básico desarrollado con **Python**, **Flask** y **MySQL** para administrar las reservas, habitaciones y facturación de un hotel.

---

## 📋 Prerrequisitos

Antes de empezar, debemos de instalar estas librerias de Python:

* **Python 3.8** o superior
* **pip** (el gestor de paquetes de Python)
* **Un servidor MySQL** instalado y en ejecución

---

## 🚀 Guía de Instalación y Ejecución

Damos por sentado que Git está instalado en el sistema

### 1️⃣ Clonar el Repositorio

Abre tu terminal y clona este proyecto:

```bash
git clone <URL_DEL_REPOSITORIO>
cd DUNAMYS_Hotel
```

---

### 2️⃣ Configurar la Base de Datos

El servicio de **MySQL** debe de estar corriendo. Luego, se crea la base de datos que usará la aplicación.

1. Conectar cliente de MySQL.
2. Crea la base de datos:

```sql
CREATE DATABASE gestion_hoteles;
```

3. Ejecutar script SQL `gestion_hoteles.sql`

---

### 3️⃣ Configurar el Entorno de Python

Vamos a crear un **entorno virtual** para instalar las dependencias de forma aislada.

Crear el entorno virtual:

```bash
python -m venv venv
```

Activar el entorno virtual:

**En Windows (CMD o PowerShell):**

```bash
.\venv\Scripts\activate
```

**En macOS / Linux:**

```bash
source venv/bin/activate
```

En caso de éxito la terminal mostrará `(venv)` al inicio.

---

### 4️⃣ Instala las Dependencias

Con el entorno activo, instalar todas las librerías necesarias con un solo comando:

```bash
pip install -r requirements.txt
```

---

### 5️⃣ Configura la Conexión a la Base de Datos

Abrir el archivo **`app.py`** en el editor de código y modificar la variable `db_password` con la contraseña definida en elservidor MySQL:

```python
# En app.py, buscar esta sección y poner contraseña
db_user = 'root'
db_password = 'password_aqui'
db_host = 'localhost'
db_name = 'gestion_hoteles'
```

---

## ▶️ Ejecutar la Aplicación

Para iniciar el servidor de desarrollo de Flask solo correo:

```bash
python app.py
```

Abrir navegador web y pegar este socket:

👉 [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## 📚 Marco Teórico del Proyecto

Revisar documento del proyecto en proceso, en Google Docs:
[Ver marco teórico del proyecto](https://docs.google.com/document/d/1fbgAonbyKHCFB_DUtclEg1hVZvBZ4U-9tt3Xxhka8Ao/)


