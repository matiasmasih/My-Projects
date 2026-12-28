"""
ShopMate - Receipt Model
Data access for receipts table.
"""
from config.database import query_one, query_all, execute


def create_receipt(user_id, filename, note=None):
    """Save a receipt photo record."""
    return execute(
        "INSERT INTO receipts (user_id, filename, note) VALUES (?, ?, ?)",
        (user_id, filename, note),
    )


def get_user_receipts(user_id):
    """All receipts for a user, newest first."""
    return query_all(
        "SELECT id, filename, note, created_at FROM receipts "
        "WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    )


def get_receipt(receipt_id, user_id):
    """One receipt belonging to the user."""
    return query_one(
        "SELECT id, filename, note, created_at FROM receipts "
        "WHERE id = ? AND user_id = ?",
        (receipt_id, user_id),
    )


def delete_receipt(receipt_id, user_id):
    """Delete a receipt record belonging to the user."""
    execute(
        "DELETE FROM receipts WHERE id = ? AND user_id = ?",
        (receipt_id, user_id),
    )
    return True
