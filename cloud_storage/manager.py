"""
Cloud Storage Integration Module
Handles uploading and retrieving files from cloud storage
"""
import logging
from typing import Dict, List, Optional
from pathlib import Path
import firebase_admin
from firebase_admin import credentials, storage
import os
from decouple import config

logger = logging.getLogger(__name__)


class CloudStorageManager:
    """Manage cloud storage operations using Firebase"""
    
    def __init__(self, use_firebase=False):
        self.use_firebase = use_firebase
        self.bucket = None
        self.uploaded_files = {}
        
        if use_firebase:
            self._initialize_firebase()
    
    def _initialize_firebase(self):
        """Initialize Firebase connection"""
        try:
            # Check if already initialized
            try:
                self.bucket = storage.bucket()
                logger.info("Firebase already initialized")
                return
            except:
                pass
            
            # Initialize Firebase
            cred_path = os.getenv('FIREBASE_CREDENTIALS_PATH', 'firebase_credentials.json')
            
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
                firebase_admin.initialize_app(cred, {
                    'storageBucket': config('FIREBASE_BUCKET', default='your-bucket.appspot.com')
                })
                self.bucket = storage.bucket()
                logger.info("Firebase initialized successfully")
            else:
                logger.warning("Firebase credentials file not found. Using local storage only.")
                self.use_firebase = False
        
        except Exception as e:
            logger.error(f"Error initializing Firebase: {str(e)}")
            self.use_firebase = False
    
    def upload_file(self, local_path: str, cloud_path: str) -> Dict:
        """Upload file to cloud storage"""
        try:
            local_file = Path(local_path)
            
            if not local_file.exists():
                logger.error(f"Local file not found: {local_path}")
                return {'success': False, 'error': 'File not found'}
            
            if self.use_firebase and self.bucket:
                # Upload to Firebase
                blob = self.bucket.blob(cloud_path)
                blob.upload_from_filename(local_path)
                
                url = blob.public_url
                logger.info(f"Successfully uploaded {local_path} to {cloud_path}")
                
                file_info = {
                    'success': True,
                    'local_path': local_path,
                    'cloud_path': cloud_path,
                    'url': url,
                    'size': local_file.stat().st_size,
                }
            else:
                # Local storage fallback
                cloud_dir = Path('cloud_storage') / Path(cloud_path).parent
                cloud_dir.mkdir(parents=True, exist_ok=True)
                
                full_cloud_path = Path('cloud_storage') / cloud_path
                with open(local_path, 'rb') as src:
                    with open(full_cloud_path, 'wb') as dst:
                        dst.write(src.read())
                
                logger.info(f"File stored locally at {full_cloud_path}")
                
                file_info = {
                    'success': True,
                    'local_path': local_path,
                    'cloud_path': str(full_cloud_path),
                    'size': local_file.stat().st_size,
                }
            
            self.uploaded_files[cloud_path] = file_info
            return file_info
        
        except Exception as e:
            logger.error(f"Error uploading file: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def download_file(self, cloud_path: str, local_path: str) -> bool:
        """Download file from cloud storage"""
        try:
            if self.use_firebase and self.bucket:
                # Download from Firebase
                blob = self.bucket.blob(cloud_path)
                
                # Create local directory if needed
                Path(local_path).parent.mkdir(parents=True, exist_ok=True)
                
                blob.download_to_filename(local_path)
                logger.info(f"Successfully downloaded {cloud_path} to {local_path}")
                return True
            else:
                # Local storage fallback
                cloud_file = Path('cloud_storage') / cloud_path
                
                if not cloud_file.exists():
                    logger.error(f"Cloud file not found: {cloud_file}")
                    return False
                
                Path(local_path).parent.mkdir(parents=True, exist_ok=True)
                
                with open(cloud_file, 'rb') as src:
                    with open(local_path, 'wb') as dst:
                        dst.write(src.read())
                
                logger.info(f"File retrieved from local storage to {local_path}")
                return True
        
        except Exception as e:
            logger.error(f"Error downloading file: {str(e)}")
            return False
    
    def list_files(self, prefix: str = '') -> List[Dict]:
        """List files in cloud storage"""
        try:
            files = []
            
            if self.use_firebase and self.bucket:
                # List from Firebase
                blobs = self.bucket.list_blobs(prefix=prefix)
                
                for blob in blobs:
                    files.append({
                        'name': blob.name,
                        'size': blob.size,
                        'updated': blob.updated,
                    })
            else:
                # List from local storage
                cloud_dir = Path('cloud_storage') / prefix
                
                if cloud_dir.exists():
                    for file in cloud_dir.rglob('*'):
                        if file.is_file():
                            files.append({
                                'name': str(file.relative_to(Path('cloud_storage'))),
                                'size': file.stat().st_size,
                                'updated': file.stat().st_mtime,
                            })
            
            logger.info(f"Listed {len(files)} files in cloud storage")
            return files
        
        except Exception as e:
            logger.error(f"Error listing files: {str(e)}")
            return []
    
    def delete_file(self, cloud_path: str) -> bool:
        """Delete file from cloud storage"""
        try:
            if self.use_firebase and self.bucket:
                blob = self.bucket.blob(cloud_path)
                blob.delete()
                logger.info(f"Successfully deleted {cloud_path}")
            else:
                cloud_file = Path('cloud_storage') / cloud_path
                if cloud_file.exists():
                    cloud_file.unlink()
                    logger.info(f"Successfully deleted {cloud_file}")
            
            return True
        
        except Exception as e:
            logger.error(f"Error deleting file: {str(e)}")
            return False
    
    def file_exists(self, cloud_path: str) -> bool:
        """Check if file exists in cloud storage"""
        try:
            if self.use_firebase and self.bucket:
                blob = self.bucket.blob(cloud_path)
                return blob.exists()
            else:
                cloud_file = Path('cloud_storage') / cloud_path
                return cloud_file.exists()
        
        except Exception as e:
            logger.error(f"Error checking file existence: {str(e)}")
            return False
    
    def create_metadata_file(self, cloud_path: str, metadata: Dict) -> bool:
        """Create metadata file for uploaded content"""
        try:
            import json
            
            metadata_path = cloud_path.replace('.html', '_metadata.json')
            
            metadata_content = json.dumps({
                'original_file': cloud_path,
                'upload_timestamp': str(Path(cloud_path).stat().st_mtime if Path(cloud_path).exists() else ''),
                'file_metadata': metadata,
            }, indent=2)
            
            if self.use_firebase and self.bucket:
                blob = self.bucket.blob(metadata_path)
                blob.upload_from_string(metadata_content, content_type='application/json')
            else:
                metadata_file = Path('cloud_storage') / metadata_path
                metadata_file.parent.mkdir(parents=True, exist_ok=True)
                metadata_file.write_text(metadata_content)
            
            logger.info(f"Metadata saved for {cloud_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error creating metadata: {str(e)}")
            return False
    
    def get_file_url(self, cloud_path: str) -> Optional[str]:
        """Get public URL for a file"""
        try:
            if self.use_firebase and self.bucket:
                blob = self.bucket.blob(cloud_path)
                return blob.public_url
            else:
                # For local storage, return local path
                return str(Path('cloud_storage') / cloud_path)
        
        except Exception as e:
            logger.error(f"Error getting file URL: {str(e)}")
            return None
