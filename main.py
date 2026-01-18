"""
Service de visualisation des vidéos stockées par app_agregation (AWS Version).
Inclut une interface web React pour la visualisation.

Ce microservice permet de:
1. Lister toutes les vidéos agrégées
2. Streamer une vidéo en passant son video_id
3. Rechercher une vidéo par source_video_id (ID du service principal)
4. Interface web moderne pour naviguer et visualiser les vidéos

Il partage la même infrastructure AWS (S3 + DynamoDB) que app_agregation.
"""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, HTMLResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ConfigDict
from pydantic_settings import BaseSettings
from typing import List, Optional
from datetime import datetime
from enum import Enum
from decimal import Decimal
from pathlib import Path
import aioboto3
from botocore.exceptions import ClientError
import logging
import uvicorn
from contextlib import asynccontextmanager

# ========== Configuration ==========

class Settings(BaseSettings):
    """Configuration partagée avec app_agregation (AWS S3 + DynamoDB)."""
    
    # Server
    HOST: str = "127.0.0.1"
    PORT: int = 8006
    
    # AWS Configuration - MÊMES PARAMÈTRES que app_agregation
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    
    # S3 Configuration
    S3_BUCKET_NAME: str = "mon-bucket-vidp"
    S3_PREFIX: str = "videos/"
    S3_PRESIGNED_URL_EXPIRATION: int = 3600  # 1 hour
    
    # DynamoDB Configuration
    DYNAMODB_TABLE_NAME: str = "vidp-metadata"
    DYNAMODB_ENDPOINT_URL: Optional[str] = None  # For local DynamoDB
    
    # Streaming
    CHUNK_SIZE: int = 1024 * 1024  # 1MB chunks
    STREAM_BUFFER_SIZE: int = 10 * 1024 * 1024  # 10MB buffer for S3 streaming
    
    # API
    API_TITLE: str = "Video Visualisation Service (AWS)"
    API_VERSION: str = "2.0.0"
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }

settings = Settings()

# ========== Logging ==========

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ========== Models ==========

class VideoStatus(str, Enum):
    """Video processing status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    SAVED = "saved"
    FAILED = "failed"

class VideoMetadata(BaseModel):
    """Modèle de métadonnées vidéo (compatible avec DynamoDB)."""
    videoId: Optional[str] = Field(None, description="Unique video ID (UUID)")
    id: Optional[str] = Field(None, description="Alias for videoId")
    source_video_id: Optional[str] = Field(None, description="ID de la vidéo source (vidp-fastapi-service)")
    filename: str = Field(..., description="Original filename")
    file_path: str = Field(..., description="Storage path (S3 key)")
    s3_key: Optional[str] = Field(None, description="S3 object key")
    link: str = Field(..., description="Full URL to access the video")
    status: VideoStatus = Field(default=VideoStatus.PENDING)
    file_size: Optional[int] = None
    duration: Optional[float] = None
    resolution: Optional[str] = None
    
    # 🆕 Nouveaux champs pour langue et animaux
    detected_language: Optional[str] = Field(None, description="Langue détectée dans la vidéo")
    animals_detected: Optional[List[str]] = Field(None, description="Liste des animaux détectés")
    
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    model_config = ConfigDict(populate_by_name=True)

class VideoListResponse(BaseModel):
    """Réponse pour la liste des vidéos."""
    total: int
    videos: List[VideoMetadata]

class VideoStreamInfo(BaseModel):
    """Informations pour le streaming d'une vidéo."""
    video_id: str
    source_video_id: Optional[str] = None
    filename: str
    streaming_url: str
    presigned_url: Optional[str] = None  # URL S3 presignée pour download direct
    file_size: Optional[int] = None
    duration: Optional[float] = None
    resolution: Optional[str] = None
    language: Optional[str] = None  # 🆕
    animals: Optional[List[str]] = None  # 🆕
    status: str

# ========== AWS Services ==========

class AWSServices:
    """Gestionnaire des services AWS (S3 + DynamoDB)."""
    
    _session: Optional[aioboto3.Session] = None
    
    @classmethod
    def _get_session(cls) -> aioboto3.Session:
        """Get or create aioboto3 session."""
        if cls._session is None:
            session_kwargs = {}
            
            if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
                session_kwargs = {
                    "aws_access_key_id": settings.AWS_ACCESS_KEY_ID,
                    "aws_secret_access_key": settings.AWS_SECRET_ACCESS_KEY,
                    "region_name": settings.AWS_REGION
                }
            else:
                session_kwargs = {"region_name": settings.AWS_REGION}
            
            cls._session = aioboto3.Session(**session_kwargs)
        
        return cls._session
    
    @classmethod
    async def initialize(cls):
        """Initialize AWS services and verify connections."""
        try:
            # Test S3 connection
            session = cls._get_session()
            async with session.client("s3") as s3:
                await s3.head_bucket(Bucket=settings.S3_BUCKET_NAME)
                logger.info(f"✅ S3 bucket verified: {settings.S3_BUCKET_NAME}")
            
            # Test DynamoDB connection
            client_kwargs = {}
            if settings.DYNAMODB_ENDPOINT_URL:
                client_kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            
            async with session.client("dynamodb", **client_kwargs) as dynamodb:
                await dynamodb.describe_table(TableName=settings.DYNAMODB_TABLE_NAME)
                logger.info(f"✅ DynamoDB table verified: {settings.DYNAMODB_TABLE_NAME}")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize AWS services: {e}")
            raise
    
    @classmethod
    async def get_video_metadata(cls, video_id: str) -> Optional[dict]:
        """Récupère les métadonnées d'une vidéo depuis DynamoDB."""
        try:
            session = cls._get_session()
            client_kwargs = {}
            if settings.DYNAMODB_ENDPOINT_URL:
                client_kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            
            async with session.resource("dynamodb", **client_kwargs) as dynamodb:
                table = await dynamodb.Table(settings.DYNAMODB_TABLE_NAME)
                response = await table.get_item(Key={"videoId": video_id})
                
                if "Item" in response:
                    return cls._convert_dynamodb_to_dict(response["Item"])
                return None
                
        except Exception as e:
            logger.error(f"Error getting video metadata for {video_id}: {e}")
            return None
    
    @classmethod
    async def get_video_by_source_id(cls, source_video_id: str) -> Optional[dict]:
        """Récupère une vidéo par son source_video_id."""
        try:
            session = cls._get_session()
            client_kwargs = {}
            if settings.DYNAMODB_ENDPOINT_URL:
                client_kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            
            async with session.resource("dynamodb", **client_kwargs) as dynamodb:
                table = await dynamodb.Table(settings.DYNAMODB_TABLE_NAME)
                
                # Scan pour trouver par source_video_id (pas optimal, mais simple)
                response = await table.scan(
                    FilterExpression="source_video_id = :sid",
                    ExpressionAttributeValues={":sid": source_video_id}
                )
                
                if response.get("Items"):
                    return cls._convert_dynamodb_to_dict(response["Items"][0])
                return None
                
        except Exception as e:
            logger.error(f"Error getting video by source_id {source_video_id}: {e}")
            return None
    
    @classmethod
    async def list_videos(cls, status_filter: Optional[str] = None, limit: int = 100) -> List[dict]:
        """Liste toutes les vidéos disponibles."""
        try:
            session = cls._get_session()
            client_kwargs = {}
            if settings.DYNAMODB_ENDPOINT_URL:
                client_kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            
            async with session.resource("dynamodb", **client_kwargs) as dynamodb:
                table = await dynamodb.Table(settings.DYNAMODB_TABLE_NAME)
                
                if status_filter:
                    response = await table.scan(
                        FilterExpression="#status = :status",
                        ExpressionAttributeNames={"#status": "status"},
                        ExpressionAttributeValues={":status": status_filter},
                        Limit=limit
                    )
                else:
                    response = await table.scan(Limit=limit)
                
                return [cls._convert_dynamodb_to_dict(item) for item in response.get("Items", [])]
                
        except Exception as e:
            logger.error(f"Error listing videos: {e}")
            return []
    
    @classmethod
    async def get_presigned_url(cls, s3_key: str, expiration: int = None) -> Optional[str]:
        """Génère une URL S3 presignée pour accès direct."""
        try:
            if expiration is None:
                expiration = settings.S3_PRESIGNED_URL_EXPIRATION
            
            session = cls._get_session()
            async with session.client("s3") as s3:
                url = await s3.generate_presigned_url(
                    "get_object",
                    Params={
                        "Bucket": settings.S3_BUCKET_NAME,
                        "Key": s3_key
                    },
                    ExpiresIn=expiration
                )
                return url
                
        except Exception as e:
            logger.error(f"Error generating presigned URL for {s3_key}: {e}")
            return None
    
    @classmethod
    async def stream_from_s3(cls, s3_key: str, start: int = 0, end: Optional[int] = None):
        """Stream vidéo depuis S3 avec support des range requests."""
        try:
            session = cls._get_session()
            async with session.client("s3") as s3:
                # Construire le range header
                range_header = f"bytes={start}-"
                if end is not None:
                    range_header += str(end)
                
                logger.info(f"Attempting to stream from S3 - Bucket: {settings.S3_BUCKET_NAME}, Key: {s3_key}, Range: {range_header}")
                
                response = await s3.get_object(
                    Bucket=settings.S3_BUCKET_NAME,
                    Key=s3_key,
                    Range=range_header
                )
                
                # Stream le contenu depuis S3
                body = response["Body"]
                while True:
                    chunk = await body.read(settings.CHUNK_SIZE)
                    if not chunk:
                        break
                    yield chunk
                        
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            if error_code == 'NoSuchKey':
                logger.error(f"❌ File not found on S3: {s3_key} (Bucket: {settings.S3_BUCKET_NAME})")
                logger.error(f"   Full key attempted: {s3_key}")
                logger.error(f"   Please verify the file exists on S3 at this location")
            else:
                logger.error(f"S3 ClientError when streaming {s3_key}: {error_code} - {e}")
            raise
        except Exception as e:
            logger.error(f"Error streaming from S3 {s3_key}: {e}")
            raise
    
    @classmethod
    async def get_file_size(cls, s3_key: str) -> Optional[int]:
        """Récupère la taille d'un fichier sur S3."""
        try:
            session = cls._get_session()
            async with session.client("s3") as s3:
                response = await s3.head_object(
                    Bucket=settings.S3_BUCKET_NAME,
                    Key=s3_key
                )
                return response.get("ContentLength")
                
        except Exception as e:
            logger.error(f"Error getting file size for {s3_key}: {e}")
            return None
    
    @staticmethod
    def _convert_dynamodb_to_dict(item: dict) -> dict:
        """Convertit les types DynamoDB (Decimal) en types Python standard."""
        if isinstance(item, dict):
            # Correction: si le champ est 'animals_detected' et c'est un dict, renvoyer la liste des clés
            if 'animals_detected' in item and isinstance(item['animals_detected'], dict):
                item['animals_detected'] = list(item['animals_detected'].keys())
            return {k: AWSServices._convert_dynamodb_to_dict(v) for k, v in item.items()}
        elif isinstance(item, list):
            return [AWSServices._convert_dynamodb_to_dict(v) for v in item]
        elif isinstance(item, Decimal):
            return int(item) if item % 1 == 0 else float(item)
        else:
            return item

# ========== Application FastAPI ==========

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Video Visualisation Service (AWS)...")
    await AWSServices.initialize()
    logger.info(f"Server starting on {settings.HOST}:{settings.PORT}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Video Visualisation Service...")

app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="Service de visualisation des vidéos agrégées (AWS S3 + DynamoDB)",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🆕 Monter le dossier static pour l'interface web
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    logger.info(f"✅ Static files mounted from: {static_dir}")
else:
    logger.warning(f"⚠️ Static directory not found: {static_dir}")

# ========== Routes Web Interface ==========

@app.get("/", response_class=HTMLResponse, tags=["Web Interface"])
async def web_interface():
    """
    Serve the React-based web interface for video visualization.
    """
    static_dir = Path(__file__).parent / "static"
    index_file = static_dir / "index.html"
    
    if index_file.exists():
        return FileResponse(index_file)
    else:
        # Fallback si le fichier n'existe pas
        return HTMLResponse("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>VidP Platform</title>
            <style>
                body { 
                    font-family: Arial, sans-serif; 
                    background: #111827; 
                    color: white; 
                    display: flex; 
                    align-items: center; 
                    justify-content: center; 
                    height: 100vh; 
                    margin: 0;
                }
                .container {
                    text-align: center;
                    padding: 40px;
                    background: #1f2937;
                    border-radius: 10px;
                }
                a { color: #8b5cf6; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>🎬 VidP Platform</h1>
                <p>Interface web non disponible.</p>
                <p>Consultez <a href="/docs">/docs</a> pour l'API REST.</p>
            </div>
        </body>
        </html>
        """)

# ========== Routes API ==========

@app.get("/api/health")
async def health_check():
    """Vérifie l'état du service et des connexions AWS."""
    s3_ok = False
    dynamodb_ok = False
    video_count = 0
    
    try:
        session = AWSServices._get_session()
        
        # Test S3
        try:
            async with session.client("s3") as s3:
                await s3.head_bucket(Bucket=settings.S3_BUCKET_NAME)
                s3_ok = True
        except Exception:
            pass
        
        # Test DynamoDB
        try:
            client_kwargs = {}
            if settings.DYNAMODB_ENDPOINT_URL:
                client_kwargs["endpoint_url"] = settings.DYNAMODB_ENDPOINT_URL
            
            async with session.client("dynamodb", **client_kwargs) as dynamodb:
                response = await dynamodb.describe_table(TableName=settings.DYNAMODB_TABLE_NAME)
                dynamodb_ok = True
                video_count = response.get("Table", {}).get("ItemCount", 0)
        except Exception:
            pass
    
    except Exception:
        pass
    
    return {
        "status": "healthy" if (s3_ok and dynamodb_ok) else "degraded",
        "service": settings.API_TITLE,
        "version": settings.API_VERSION,
        "aws": {
            "region": settings.AWS_REGION,
            "s3_connected": s3_ok,
            "s3_bucket": settings.S3_BUCKET_NAME,
            "dynamodb_connected": dynamodb_ok,
            "dynamodb_table": settings.DYNAMODB_TABLE_NAME,
            "videos_in_db": video_count
        }
    }

@app.get("/api/videos", response_model=VideoListResponse)
async def list_videos(
    status_filter: Optional[VideoStatus] = None,
    limit: int = 100
):
    """
    Liste toutes les vidéos disponibles depuis DynamoDB.
    """
    try:
        status_str = status_filter.value if status_filter else None
        videos = await AWSServices.list_videos(status_filter=status_str, limit=limit)
        
        return VideoListResponse(
            total=len(videos),
            videos=[VideoMetadata(**video) for video in videos]
        )
    except Exception as e:
        logger.error(f"Erreur lors de la liste des vidéos: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/videos/{video_id}", response_model=VideoStreamInfo)
async def get_video_info(video_id: str):
    """
    Récupère les informations d'une vidéo par son ID.
    """
    try:
        video = await AWSServices.get_video_metadata(video_id)
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vidéo non trouvée: {video_id}"
            )
        
        # Générer URL presignée
        s3_key = video.get("s3_key") or video.get("file_path", "").replace(settings.S3_PREFIX, "")
        presigned_url = await AWSServices.get_presigned_url(s3_key)
        
        return VideoStreamInfo(
            video_id=video.get("videoId") or video.get("id"),
            source_video_id=video.get("source_video_id"),
            filename=video.get("filename", "unknown"),
            streaming_url=f"/api/stream/{video_id}",
            presigned_url=presigned_url,
            file_size=video.get("file_size"),
            duration=video.get("duration"),
            resolution=video.get("resolution"),
            language=video.get("detected_language"),  # 🆕
            animals=video.get("animals_detected"),  # 🆕
            status=video.get("status", "unknown")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la récupération de la vidéo {video_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/videos/by-source/{source_video_id}", response_model=VideoStreamInfo)
async def get_video_by_source_id(source_video_id: str):
    """
    Récupère une vidéo par son ID source (vidp-fastapi-service).
    """
    try:
        video = await AWSServices.get_video_by_source_id(source_video_id)
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Aucune vidéo agrégée trouvée pour source_video_id: {source_video_id}"
            )
        
        video_id = video.get("videoId") or video.get("id")
        
        # Générer URL presignée
        s3_key = video.get("s3_key") or video.get("file_path", "").replace(settings.S3_PREFIX, "")
        presigned_url = await AWSServices.get_presigned_url(s3_key)
        
        return VideoStreamInfo(
            video_id=video_id,
            source_video_id=source_video_id,
            filename=video.get("filename", "unknown"),
            streaming_url=f"/api/stream/{video_id}",
            presigned_url=presigned_url,
            file_size=video.get("file_size"),
            duration=video.get("duration"),
            resolution=video.get("resolution"),
            language=video.get("detected_language"),  # 🆕
            animals=video.get("animals_detected"),  # 🆕
            status=video.get("status", "unknown")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la recherche par source_video_id {source_video_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stream/{video_id}")
async def stream_video(video_id: str, request: Request):
    """
    Streame une vidéo depuis S3 avec support des range requests.
    """
    try:
        # Récupérer les métadonnées depuis DynamoDB
        video = await AWSServices.get_video_metadata(video_id)
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vidéo non trouvée: {video_id}"
            )
        
        # Vérifier le statut
        if video.get("status") != "saved":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vidéo non disponible (statut: {video.get('status')})"
            )
        
        # Récupérer la clé S3 (sans préfixe dans DynamoDB)
        s3_key_base = video.get("s3_key") or video.get("file_path", "").replace(settings.S3_PREFIX, "")
        
        # Ajouter le préfixe S3 pour construire la clé complète
        s3_key_full = f"{settings.S3_PREFIX}{s3_key_base}" if not s3_key_base.startswith(settings.S3_PREFIX) else s3_key_base
        
        logger.info(f"Streaming video {video_id} from S3: {s3_key_full}")
        
        # Récupérer la taille du fichier
        file_size = video.get("file_size") or await AWSServices.get_file_size(s3_key_full)
        
        if not file_size:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Fichier vidéo non trouvé sur S3"
            )
        
        # Gérer les range requests
        range_header = request.headers.get("range")
        
        if range_header:
            # Parser le range header
            range_match = range_header.replace("bytes=", "").split("-")
            try:
                start = int(range_match[0]) if range_match[0] else 0
                end = int(range_match[1]) if len(range_match) > 1 and range_match[1] else file_size - 1
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_416_REQUESTED_RANGE_NOT_SATISFIABLE,
                    detail="Format de range invalide"
                )
            
            if start >= file_size or end >= file_size or start > end:
                raise HTTPException(
                    status_code=status.HTTP_416_REQUESTED_RANGE_NOT_SATISFIABLE,
                    detail="Range invalide"
                )
            
            chunk_size = end - start + 1
            
            headers = {
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Accept-Ranges": "bytes",
                "Content-Length": str(chunk_size),
                "Content-Type": "video/mp4",
            }
            
            logger.debug(f"Streaming range {start}-{end}/{file_size} for video {video_id}")
            
            return StreamingResponse(
                AWSServices.stream_from_s3(s3_key_full, start, end),
                status_code=206,
                headers=headers
            )
        
        # Pas de range header - streamer tout le fichier
        headers = {
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size),
            "Content-Type": "video/mp4",
        }
        
        logger.info(f"Streaming complet de la vidéo {video_id} depuis S3 ({file_size} bytes)")
        
        return StreamingResponse(
            AWSServices.stream_from_s3(s3_key_full),
            headers=headers,
            media_type="video/mp4"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors du streaming de la vidéo {video_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/download/{video_id}")
async def download_video(video_id: str, expiration: int = 3600):
    """
    Génère une URL S3 presignée pour téléchargement direct.
    """
    try:
        video = await AWSServices.get_video_metadata(video_id)
        
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Vidéo non trouvée: {video_id}"
            )
        
        s3_key = video.get("s3_key") or video.get("file_path", "").replace(settings.S3_PREFIX, "")
        presigned_url = await AWSServices.get_presigned_url(s3_key, expiration)
        
        if not presigned_url:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Impossible de générer l'URL presignée"
            )
        
        # Redirect vers l'URL presignée
        return RedirectResponse(url=presigned_url)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la génération de l'URL de téléchargement: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== Main ==========

if __name__ == "__main__":
    logger.info(f"🚀 Démarrage du service de visualisation (AWS) sur {settings.HOST}:{settings.PORT}")
    logger.info(f"📦 S3 Bucket: {settings.S3_BUCKET_NAME}")
    logger.info(f"🗄️ DynamoDB Table: {settings.DYNAMODB_TABLE_NAME}")
    logger.info(f"🌍 AWS Region: {settings.AWS_REGION}")
    logger.info(f"🌐 Interface web: http://{settings.HOST}:{settings.PORT}/")
    logger.info(f"📚 Documentation API: http://{settings.HOST}:{settings.PORT}/docs")
    
    uvicorn.run(
        app,
        host=settings.HOST,
        port=settings.PORT,
        log_level="info"
    )