from app.core.firebase import init_firebase, get_firestore_db, get_storage_bucket


def test_firebase_graceful_fallback():
    """Verify that Firebase initialization returns False gracefully when no service account is present."""
    success = init_firebase()
    assert success is False
    assert get_firestore_db() is None
    assert get_storage_bucket() is None
