from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime

from datetime import datetime, timezone

class Base(DeclarativeBase):
    pass

class Track(Base):
    __tablename__ = "tracks"
    listening_events: Mapped[list["ListeningEvent"]] = relationship(back_populates="track")

    id: Mapped[int] = mapped_column(primary_key=True)
    spotify_track_uri: Mapped[str | None] = mapped_column(unique=True, nullable=True)
    title: Mapped[str] = mapped_column(nullable=False)
    artist: Mapped[str] = mapped_column(nullable=False)
    album: Mapped[str | None] = mapped_column(nullable=True)

class ListeningEvent(Base):
    __tablename__ = "listening_events"
    track: Mapped["Track"] = relationship(back_populates="listening_events")
    user: Mapped["User"] = relationship(back_populates="listening_events")

    id: Mapped[int] = mapped_column(primary_key=True)
    track_id: Mapped[int] = mapped_column(ForeignKey("tracks.id"), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ms_played: Mapped[int] = mapped_column(nullable=False)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

class User(Base):
    __tablename__ = "users"
    listening_events: Mapped[list["ListeningEvent"]] = relationship(back_populates="user")
    historical_import: Mapped["HistoricalImport | None"] = relationship(back_populates="user")

    id: Mapped[int] = mapped_column(primary_key=True)
    spotify_user_id: Mapped[str | None] = mapped_column(unique=True, nullable=True)


class HistoricalImport(Base):
    __tablename__ = "historical_imports"
    user: Mapped["User"] = relationship(back_populates="historical_import")

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, unique=True)
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    total_events: Mapped[int] = mapped_column(nullable=False)