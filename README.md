# 🎬 Video Visualisation Service (AWS)

Microservice de visualisation et de streaming des vidéos stockées par `app_agregation` sur AWS S3 avec métadonnées DynamoDB.

## 📋 Description

Ce service permet de :
- ✅ Lister toutes les vidéos agrégées depuis DynamoDB
- ✅ Streamer des vidéos depuis AWS S3 avec support des range requests
- ✅ Rechercher une vidéo par `video_id` ou `source_video_id`
- ✅ Générer des URLs S3 presignées pour téléchargement direct
- ✅ Afficher les métadonnées complètes des vidéos

## 🏗️ Architecture

```
┌─────────────────┐
│  Client Web     │
└────────┬────────┘
         │ HTTP/REST
         ▼
┌─────────────────────────┐
│ Video Visualisation API │
│   (FastAPI + Python)    │
└─────┬──────────┬────────┘
      │          │
      ▼          ▼
┌──────────┐  ┌──────────┐
│ AWS S3   │  │ DynamoDB │
│ (Videos) │  │ (Metadata)│
└──────────┘  └──────────┘
```

## 🚀 Installation

### Prérequis

- Python 3.9+
- Compte AWS avec accès à S3 et DynamoDB
- Credentials AWS configurés

### Installation des dépendances

```bash
# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt
```

## ⚙️ Configuration

### 1. Fichier `.env`

Copiez `.env.example` vers `.env` et configurez vos paramètres :

```bash
cp .env.example .env
```

### 2. Configuration AWS

**Option A : Variables d'environnement (Recommandé pour production)**
```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=us-east-1
```

**Option B : Fichier `.env`**
```properties
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_REGION=us-east-1
```

**Option C : IAM Roles (Recommandé pour EC2/ECS)**
- Pas besoin de credentials explicites
- Utilisez un rôle IAM attaché à votre instance

### 3. Configuration S3 et DynamoDB

Assurez-vous que votre bucket S3 et table DynamoDB existent et sont configurés correctement.

```properties
S3_BUCKET_NAME=mon-bucket-vidp
S3_PREFIX=videos/
DYNAMODB_TABLE_NAME=vidp-metadata
```

## 🎯 Utilisation

### Démarrage du service

```bash
# Mode développement
python main.py

# Ou avec uvicorn directement
uvicorn main:app --host 0.0.0.0 --port 8006 --reload
```

Le service sera accessible sur : `http://localhost:8006`

### API Endpoints

#### 📊 Health Check
```bash
GET /api/health
```

#### 📋 Lister toutes les vidéos
```bash
GET /api/videos
GET /api/videos?status_filter=saved&limit=50
```

#### 🎥 Obtenir les informations d'une vidéo
```bash
GET /api/videos/{video_id}
GET /api/videos/by-source/{source_video_id}
```

#### 🎬 Streamer une vidéo
```bash
GET /api/stream/{video_id}
```

#### 📥 Télécharger une vidéo (URL presignée)
```bash
GET /api/download/{video_id}?expiration=3600
```

### Exemples d'utilisation

#### Avec curl

```bash
# Lister les vidéos
curl http://localhost:8006/api/videos

# Streamer une vidéo
curl http://localhost:8006/api/stream/{video_id} -o video.mp4

# Obtenir une URL de téléchargement
curl http://localhost:8006/api/download/{video_id}
```

#### Avec HTML5 Video Player

```html
<video controls width="640">
  <source src="http://localhost:8006/api/stream/{video_id}" type="video/mp4">
</video>
```

#### Avec Python requests

```python
import requests

# Lister les vidéos
response = requests.get("http://localhost:8006/api/videos")
videos = response.json()

# Streamer une vidéo
video_id = videos["videos"][0]["videoId"]
stream_response = requests.get(f"http://localhost:8006/api/stream/{video_id}", stream=True)

with open("downloaded_video.mp4", "wb") as f:
    for chunk in stream_response.iter_content(chunk_size=8192):
        f.write(chunk)
```

## 📚 Documentation API

Une fois le service démarré, accédez à :

- **Documentation Swagger** : http://localhost:8006/docs
- **Documentation ReDoc** : http://localhost:8006/redoc
- **Page d'accueil** : http://localhost:8006/

## 🔧 Configuration avancée

### Variables d'environnement disponibles

| Variable | Description | Défaut |
|----------|-------------|---------|
| `HOST` | Adresse d'écoute du serveur | `127.0.0.1` |
| `PORT` | Port du serveur | `8006` |
| `AWS_ACCESS_KEY_ID` | Clé d'accès AWS | - |
| `AWS_SECRET_ACCESS_KEY` | Clé secrète AWS | - |
| `AWS_REGION` | Région AWS | `us-east-1` |
| `S3_BUCKET_NAME` | Nom du bucket S3 | `mon-bucket-vidp` |
| `S3_PREFIX` | Préfixe des objets S3 | `videos/` |
| `S3_PRESIGNED_URL_EXPIRATION` | Durée des URLs presignées (s) | `3600` |
| `DYNAMODB_TABLE_NAME` | Nom de la table DynamoDB | `vidp-metadata` |
| `DYNAMODB_ENDPOINT_URL` | URL personnalisée pour DynamoDB Local | - |
| `CHUNK_SIZE` | Taille des chunks de streaming | `1048576` (1MB) |
| `STREAM_BUFFER_SIZE` | Taille du buffer S3 | `10485760` (10MB) |

### Streaming avec Range Requests

Le service supporte les **HTTP Range Requests** pour permettre :
- La lecture à partir d'une position spécifique
- La navigation dans la timeline (seek)
- Le streaming adaptatif

Exemple :
```bash
curl -H "Range: bytes=0-1048575" http://localhost:8006/api/stream/{video_id}
```

## 🔒 Sécurité

### Bonnes pratiques

1. **Ne jamais committer les credentials AWS** dans le code
2. Utiliser des **rôles IAM** en production (EC2, ECS, Lambda)
3. Configurer des **bucket policies S3** restrictives
4. Activer le **chiffrement S3** (SSE-S3 ou SSE-KMS)
5. Limiter l'**expiration des URLs presignées**
6. Utiliser **HTTPS** en production avec un reverse proxy

### Permissions IAM requises

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:HeadObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::mon-bucket-vidp",
        "arn:aws:s3:::mon-bucket-vidp/*"
      ]
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:Query",
        "dynamodb:Scan"
      ],
      "Resource": "arn:aws:dynamodb:us-east-1:*:table/vidp-metadata"
    }
  ]
}
```

## 🐳 Déploiement Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV HOST=0.0.0.0
ENV PORT=8006

EXPOSE 8006

CMD ["python", "main.py"]
```

Build et run :
```bash
docker build -t vidp-visualisation .
docker run -p 8006:8006 --env-file .env vidp-visualisation
```

## 📊 Monitoring et Logs

Le service utilise le module `logging` de Python. Exemples de logs :

```
2026-01-15 10:30:00 - INFO - Starting Video Visualisation Service (AWS)...
2026-01-15 10:30:01 - INFO - ✅ Connected to S3 bucket: mon-bucket-vidp
2026-01-15 10:30:01 - INFO - ✅ Connected to DynamoDB table: vidp-metadata
2026-01-15 10:30:01 - INFO - Server starting on 127.0.0.1:8006
```

## 🧪 Tests

```bash
# Installer les dépendances de test
pip install pytest pytest-asyncio httpx

# Lancer les tests
pytest tests/
```

## 🤝 Intégration avec app_agregation

Ce service partage la même infrastructure AWS :

- **Même bucket S3** : `mon-bucket-vidp`
- **Même table DynamoDB** : `vidp-metadata`
- **Même schéma de métadonnées**

`app_agregation` écrit les vidéos → Ce service les lit et les streame.

## 📝 Modèle de données (DynamoDB)

```python
{
    "videoId": "uuid-v4",                    # Partition Key
    "source_video_id": "original-id",        # ID du service principal
    "filename": "video.mp4",
    "file_path": "videos/uuid.mp4",
    "s3_key": "videos/uuid.mp4",
    "link": "http://...",
    "status": "saved",                       # pending/processing/saved/failed
    "file_size": 1048576,
    "duration": 120.5,
    "resolution": "1920x1080",
    "created_at": "2026-01-15T10:30:00Z",
    "updated_at": "2026-01-15T10:31:00Z"
}
```

## 🐛 Dépannage

### Erreur de connexion AWS

```
Vérifier que vos credentials AWS sont correctement configurés :
aws configure list
```

### Bucket S3 introuvable

```
Vérifier que le bucket existe dans la région spécifiée :
aws s3 ls s3://mon-bucket-vidp --region us-east-1
```

### Table DynamoDB introuvable

```
Vérifier que la table existe :
aws dynamodb describe-table --table-name vidp-metadata --region us-east-1
```

## 📄 Licence

MIT License

## 👥 Auteurs

Projet VidP - Master 2 Data Science
INF5141 Cloud Computing

## 🔗 Liens utiles

- [Documentation FastAPI](https://fastapi.tiangolo.com/)
- [AWS SDK for Python (Boto3)](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
- [AWS DynamoDB Documentation](https://docs.aws.amazon.com/dynamodb/)

---

**Note** : Ce service est conçu pour fonctionner en tandem avec `app_agregation`. Assurez-vous que les deux services partagent la même configuration AWS.
