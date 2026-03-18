from flask import url_for

from src.models.mongo_meta import MongoMeta
from src.models.mysql_link import MySqlLink


class DuplicateLinkError(Exception):
    """Raised when attempting to create a short link for an existing original URL."""


class LinkController:
    def __init__(self):
        self.mysql = MySqlLink()
        self.mongo = MongoMeta()

    def create_link(self, original_url: str, image_url: str, description: str) -> str:
        """Create a new short link with metadata."""
        existing = self.mysql.get_by_original(original_url)
        if existing:
            raise DuplicateLinkError(existing["short_code"])

        link = self.mysql.insert_link(original_url)
        self.mongo.insert_meta(
            link_id=link["id"],
            short_code=link["short_code"],
            image_url=image_url,
            description=description,
        )
        return link["short_code"]

    def list_links(self) -> list[dict]:
        """Return a list of links joined with their metadata."""
        mysql_links = self.mysql.list_links()
        mongo_meta = self.mongo.list_meta()
        meta_by_code = {m["short_code"]: m for m in mongo_meta}

        results = []
        for link in mysql_links:
            code = link.get("short_code")
            meta = meta_by_code.get(code, {})
            results.append(
                {
                    "original_url": link.get("original_url"),
                    "short_code": code,
                    "short_url": url_for("redirect_short", short_code=code, _external=True),
                    "image_url": meta.get("image_url"),
                    "description": meta.get("description"),
                }
            )
        return results

    def get_original_url(self, short_code: str) -> str | None:
        """Get the original URL for the given short code."""
        link = self.mysql.get_by_code(short_code)
        return link.get("original_url") if link else None
