from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from database import Base

class DiscoveredPort(Base):
    __tablename__ = "discovered_port"
    id:Mapped[int] = mapped_column(primary_key=True)
    ip:Mapped[str] = mapped_column(index=True)
    port:Mapped[int] = mapped_column(index=True)
    service:Mapped[str|None]
    banner:Mapped[str|None]
    first_seen: Mapped[datetime] = mapped_column(default=datetime.utcnow)

