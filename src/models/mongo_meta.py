from datetime import datetime

from src.config.mongo_connection import get_mongo_connection


class MongoMeta:
    def __init__(self):
        self.db = get_mongo_connection()
        self.collection = self.db["links_meta"]
        self._ensure_indexes()

    def _ensure_indexes(self) -> None:
        self.collection.create_index([("short_code", 1)], unique=True)
        self.collection.create_index([("link_id", 1)])

    def insert_meta(
        self,
        link_id: int,
        short_code: str,
        image_url: str,
        description: str,
    ) -> None:
        self.collection.insert_one(
            {
                "link_id": link_id,
                "short_code": short_code,
                "image_url": image_url,
                "description": description,
                "created_at": datetime.utcnow(),
            }
        )

    def list_meta(self) -> list[dict]:
        return list(self.collection.find({}, {"_id": 0}).sort("created_at", -1))
