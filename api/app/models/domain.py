from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship
from app.db.session import Base

class OwnershipMixin:
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

class Cemetery(Base, OwnershipMixin):
    __tablename__ = "cemeteries"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False, index=True)
    status = Column(String(50), nullable=False, default="open")
    area = Column(Numeric(10, 2), default=0)
    has_quarters = Column(Boolean, default=True)
    address = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    quarters = relationship("Quarter", back_populates="cemetery", lazy="selectin")  # eager for list page
    owner = relationship("User", lazy="joined")

class Quarter(Base, OwnershipMixin):
    __tablename__ = "quarters"
    id = Column(Integer, primary_key=True)
    cemetery_id = Column(Integer, ForeignKey("cemeteries.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    status = Column(String(50), default="active")
    x = Column(Numeric(12, 2), default=0)
    y = Column(Numeric(12, 2), default=0)
    width = Column(Numeric(12, 2), default=8)
    height = Column(Numeric(12, 2), default=6)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    cemetery = relationship("Cemetery", back_populates="quarters", lazy="joined")

class BurialPlace(Base, OwnershipMixin):
    __tablename__ = "burial_places"
    __table_args__ = (
        UniqueConstraint("cemetery_id", "quarter_id", "place_number", name="uq_burial_places_scope_number"),
    )
    id = Column(Integer, primary_key=True)
    version = Column(Integer, nullable=False, default=1)
    cemetery_id = Column(Integer, ForeignKey("cemeteries.id", ondelete="CASCADE"), nullable=False, index=True)
    quarter_id = Column(Integer, ForeignKey("quarters.id", ondelete="SET NULL"), nullable=True, index=True)
    place_number = Column(String(100), nullable=False, index=True)
    place_type = Column(String(50), nullable=False, default="single")
    status = Column(String(50), nullable=False, default="free", index=True)
    width_m = Column(Numeric(10, 2), default=2)
    height_m = Column(Numeric(10, 2), default=1.5)
    area_sq_m = Column(Numeric(10, 2), default=3)
    x = Column(Numeric(12, 2), default=0)
    y = Column(Numeric(12, 2), default=0)
    width = Column(Numeric(12, 2), default=1)
    height = Column(Numeric(12, 2), default=1)
    rotation = Column(Numeric(12, 2), default=0)
    shape = Column(String(50), nullable=False, default="rectangle")
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    cemetery = relationship("Cemetery", lazy="joined")
    quarter = relationship("Quarter", lazy="joined")

class Burial(Base, OwnershipMixin):
    __tablename__ = "burials"
    id = Column(Integer, primary_key=True)
    version = Column(Integer, nullable=False, default=1)
    quarter_id = Column(Integer, ForeignKey("quarters.id", ondelete="SET NULL"), nullable=True, index=True)
    cemetery_id = Column(Integer, ForeignKey("cemeteries.id", ondelete="CASCADE"), nullable=False, index=True)
    burial_place_id = Column(Integer, ForeignKey("burial_places.id", ondelete="SET NULL"), nullable=True, index=True)
    burial_number = Column(String(100), nullable=False, index=True)
    type = Column(String(50), nullable=False)
    status = Column(String(50), nullable=False, default="occupied")
    deceased_full_name = Column(String(255), nullable=False, index=True)
    deceased_birth_date = Column(Date)
    deceased_death_date = Column(Date)
    burial_date = Column(Date, index=True)
    responsible_person_full_name = Column(String(255))
    responsible_person_phone = Column(String(50))
    funeral_company = Column(String(255))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    cemetery = relationship("Cemetery", lazy="joined")
    quarter = relationship("Quarter", lazy="joined")
    burial_place = relationship("BurialPlace", lazy="joined")
    documents = relationship("Document", back_populates="burial", lazy="select")  # lazy: load only when needed

class Application(Base, OwnershipMixin):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True)
    kind = Column(String(80), nullable=False, default="new_burial")
    status = Column(String(50), nullable=False, default="draft")
    applicant_full_name = Column(String(255), nullable=False)
    applicant_phone = Column(String(50))
    applicant_address = Column(Text)
    applicant_passport = Column(String(255))
    deceased_full_name = Column(String(255), nullable=False, index=True)
    deceased_birth_date = Column(Date)
    deceased_death_date = Column(Date, index=True)
    burial_date = Column(Date, index=True)
    requested_cemetery_id = Column(Integer, ForeignKey("cemeteries.id", ondelete="SET NULL"), nullable=True, index=True)
    requested_quarter_id = Column(Integer, ForeignKey("quarters.id", ondelete="SET NULL"), nullable=True, index=True)
    requested_burial_place_id = Column(Integer, ForeignKey("burial_places.id", ondelete="SET NULL"), nullable=True, index=True)
    requested_burial_number = Column(String(100))
    responsible_person_full_name = Column(String(255))
    responsible_person_phone = Column(String(50))
    ritual_company = Column(String(255))
    notes = Column(Text)
    source = Column(String(50), nullable=False, default="paper")
    registered_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    requested_cemetery = relationship("Cemetery", lazy="joined", foreign_keys=[requested_cemetery_id])
    requested_quarter = relationship("Quarter", lazy="joined", foreign_keys=[requested_quarter_id])
    requested_burial_place = relationship("BurialPlace", lazy="joined", foreign_keys=[requested_burial_place_id])
    registered_by_user = relationship("User", lazy="joined", foreign_keys=[registered_by_user_id])

class Document(Base, OwnershipMixin):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    burial_id = Column(Integer, ForeignKey("burials.id", ondelete="CASCADE"), nullable=False, index=True)
    document_type = Column(String(100), nullable=False)
    file_path = Column(String(500), nullable=False)
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    burial = relationship("Burial", back_populates="documents", lazy="joined")

class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String(100), nullable=False)
    table_name = Column(String(100), nullable=False)
    record_id = Column(Integer)
    old_value = Column(Text)
    new_value = Column(Text)
    ip_address = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TaskStatus(Base, OwnershipMixin):
    __tablename__ = "task_statuses"
    id = Column(Integer, primary_key=True)
    task_id = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    attempts = Column(Integer, nullable=False, default=0)
    result = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    archived_at = Column(DateTime(timezone=True), nullable=True)


class CemeteryStatsSnapshot(Base):
    __tablename__ = "cemetery_stats_snapshots"
    id = Column(Integer, primary_key=True)
    cemetery_id = Column(Integer, ForeignKey("cemeteries.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    quarter_count = Column(Integer, nullable=False, default=0)
    burial_place_count = Column(Integer, nullable=False, default=0)
    free_place_count = Column(Integer, nullable=False, default=0)
    burial_count = Column(Integer, nullable=False, default=0)
    calculated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class QuarterStatsSnapshot(Base):
    __tablename__ = "quarter_stats_snapshots"
    id = Column(Integer, primary_key=True)
    quarter_id = Column(Integer, ForeignKey("quarters.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    burial_place_count = Column(Integer, nullable=False, default=0)
    free_place_count = Column(Integer, nullable=False, default=0)
    burial_count = Column(Integer, nullable=False, default=0)
    calculated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
