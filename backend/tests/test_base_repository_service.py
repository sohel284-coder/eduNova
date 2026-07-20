from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy import String, Uuid, create_engine
from sqlalchemy.orm import Mapped, Session, mapped_column, sessionmaker

from app.core.error_codes import ErrorCode
from app.db.base import Base
from app.exceptions.base import AppException
from app.repositories.base import BaseRepository
from app.schemas.filtering import parse_filter_params
from app.schemas.pagination import PaginationParams
from app.schemas.sorting import parse_sort_expression
from app.services.base import BaseService


class InfrastructureRecord(Base):
    __tablename__ = "test_infrastructure_records"

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    deleted_at: Mapped[datetime | None] = mapped_column(nullable=True)


@pytest.fixture
def db_session() -> Iterator[Session]:
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, class_=Session)
    with session_factory() as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_base_repository_lists_with_pagination_sorting_and_filtering(
    db_session: Session,
) -> None:
    repository = BaseRepository(db_session, InfrastructureRecord)
    repository.add(InfrastructureRecord(id=uuid4(), name="Math", status="active"))
    repository.add(InfrastructureRecord(id=uuid4(), name="Biology", status="inactive"))
    repository.add(InfrastructureRecord(id=uuid4(), name="Advanced Math", status="active"))

    records = repository.list(
        pagination=PaginationParams(page=1, size=2),
        sorting=parse_sort_expression("-name"),
        filtering=parse_filter_params({"status": ["active"]}),
    )

    assert [record.name for record in records] == ["Math", "Advanced Math"]
    assert repository.count(filtering=parse_filter_params({"status": ["active"]})) == 2


def test_base_repository_soft_deletes_when_deleted_at_exists(db_session: Session) -> None:
    repository = BaseRepository(db_session, InfrastructureRecord)
    record = repository.add(InfrastructureRecord(id=uuid4(), name="Math", status="active"))

    repository.delete(record)

    assert record.deleted_at is not None


def test_base_service_commits_crud_operations(db_session: Session) -> None:
    repository = BaseRepository(db_session, InfrastructureRecord)
    service = BaseService[
        InfrastructureRecord,
        dict[str, object],
        dict[str, object],
    ](repository, db_session)
    record_id = uuid4()

    created = service.create(
        InfrastructureRecord(id=record_id, name="Math", status="active")
    )
    updated = service.update(record_id, {"status": "inactive"})

    assert created.id == record_id
    assert updated.status == "inactive"
    assert service.get(record_id).status == "inactive"


def test_base_service_raises_not_found(db_session: Session) -> None:
    repository = BaseRepository(db_session, InfrastructureRecord)
    service = BaseService[
        InfrastructureRecord,
        dict[str, object],
        dict[str, object],
    ](repository, db_session)

    with pytest.raises(AppException) as exc_info:
        service.get(uuid4())

    assert exc_info.value.code == ErrorCode.NOT_FOUND
