# Importamos la imagen base con Python
FROM python:3.12-slim

# Creamos carpeta de trabajo del contenedor
WORKDIR /app

# Copiamos los requerimientos del servidor
COPY requirements.txt .

# Instalamos los requerimientos
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el código del API
COPY ./app ./app

# Exponer el puerto con el que va a trabajar el servidor
EXPOSE 5000

# Comando de ejecución de FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "5000", "--reload"]
