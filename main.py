from typing import Optional
from sqlalchemy import String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(100), index=True)
    description: Mapped[Optional[str]] = mapped_column(nullable=True, default=None)

    def __repr__(self) -> str:
        return f"Item(id={self.id}, title={self.title!r}, description={self.description!r})"


engine = create_engine("sqlite:///app.db", echo=False, future=True)
Base.metadata.create_all(engine)


def create_item(title: str, description: Optional[str] = None) -> Item:
    with Session(engine) as db:
        obj = Item(title=title, description=description)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj


def get_item(item_id: int) -> Optional[Item]:
    with Session(engine) as db:
        return db.get(Item, item_id)


def read_all_items() -> list[Item]:
    with Session(engine) as db:
        return db.execute(select(Item)).scalars().all()


def update_item(item_id: int, *, title: Optional[str] = None, description: Optional[str] = None) -> Optional[Item]:
    with Session(engine) as db:
        obj = db.get(Item, item_id)
        if not obj:
            return None
        if title is not None:
            obj.title = title
        if description is not None:
            obj.description = description
        db.commit()
        db.refresh(obj)
        return obj


def delete_item(item_id: int) -> bool:
    with Session(engine) as db:
        obj = db.get(Item, item_id)
        if not obj:
            return False
        db.delete(obj)
        db.commit()
        return True


if __name__ == "__main__":
    if not read_all_items():
        create_item("Первый", "демо")
        create_item("Второй")
    print(read_all_items())









