# Usa a imagem oficial e enxuta do Python 3.13
FROM python:3.13-slim

WORKDIR /app

# Copia e instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código
COPY . .

# Expõe a porta 8000 (interna do container)
EXPOSE 8000

# Inicia o servidor Uvicorn
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]