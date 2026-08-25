import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

_firebase_initialized = False
_firestore_db = None
_storage_bucket = None

try:
    import firebase_admin
    from firebase_admin import credentials, firestore, storage
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    logger.warning("firebase-admin package is not installed.")

from app.core.config import settings


def init_firebase() -> bool:
    """
    Initializes Firebase Admin SDK using service account JSON path or default credentials.
    Gracefully returns False if credentials are not provided or Firebase fails to initialize.
    """
    global _firebase_initialized, _firestore_db, _storage_bucket

    if not FIREBASE_AVAILABLE:
        return False

    if _firebase_initialized:
        return True

    cred_path = settings.FIREBASE_CREDENTIALS_PATH
    bucket_name = settings.FIREBASE_STORAGE_BUCKET

    try:
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            options = {"storageBucket": bucket_name} if bucket_name else None
            firebase_admin.initialize_app(cred, options)
            logger.info("Firebase initialized successfully with service account.")
        elif os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
            options = {"storageBucket": bucket_name} if bucket_name else None
            firebase_admin.initialize_app(options=options)
            logger.info("Firebase initialized successfully using default Google credentials.")
        else:
            logger.info("Firebase credentials not configured. Firebase features will remain inactive.")
            return False

        _firestore_db = firestore.client()
        if bucket_name:
            _storage_bucket = storage.bucket()

        _firebase_initialized = True
        return True
    except Exception as e:
        logger.error(f"Failed to initialize Firebase: {e}")
        return False


def get_firestore_db():
    """Returns Firestore DB client if initialized, else None."""
    if not _firebase_initialized:
        init_firebase()
    return _firestore_db


def get_storage_bucket():
    """Returns Firebase Storage bucket client if initialized, else None."""
    if not _firebase_initialized:
        init_firebase()
    return _storage_bucket
