"""Models."""

from .session import Base, db_session
from sqlalchemy import (
    func,
    select,
)
class BaseModel(Base):
    """Base model class."""

    __abstract__ = True

    @classmethod
    def create(cls, **kwargs):
        """Create model instance.

        :param kwargs: Properties for new object.
        :returns: new instance
        """
        obj = cls(**kwargs)
        db_session.add(obj)
        db_session.flush()
        db_session.refresh(obj)
        return obj

    @classmethod
    def get_or_create(cls, **kwargs):
        """Create many objects of the model.

        :param kwargs: Properties for new object.
        :returns: None.
        """
        if not (obj := cls.get(with_for_update=True, **kwargs)):
            obj = cls.create(**kwargs)
        return obj

    @classmethod
    def exists(cls, *args, **kwargs):
        """Check that object exists.

        :param args: arguments for select.where
        :param kwargs: filter params
        :returns: True of False
        """
        query = (
            select(1)
            .select_from(cls)
            .where(*args)
            .filter_by(**kwargs)
            .exists()
            .select()
        )
        return (db_session.execute(query)).scalar()

    @classmethod
    def get(cls, *args, with_for_update=False, **kwargs):
        """Get object.

        :param args: filter arguments
        :param with_for_update: use select for update
        :param kwargs: filter params
        :returns: object of None
        """
        return (
            cls._scalars(*args, _for_update=with_for_update, **kwargs)
        ).one_or_none()

    @classmethod
    def _scalars(
        cls,
        *args,
        _select=None,
        _order_by=None,
        _limit=None,
        _for_update=False,
        **kwargs,
    ):
        """Get scalars.

        :param _select: argument for select. Will equal to cls if None.
        :param _order_by: argument for select.order_by
        :param _limit: argument for select.limit
        :param _for_update: use select for update
        :param args: arguments for select.where
        :param kwargs: arguments for select.filter_by
        :returns: scalars
        """
        query = select(_select or cls).where(*args).filter_by(**kwargs)
        if _order_by is not None:
            query = query.order_by(_order_by)
        if _limit is not None:
            query = query.limit(_limit)
        if _for_update:
            query = query.with_for_update()
        return (db_session.execute(query)).scalars()

    @classmethod
    def get_all(cls, *args, **kwargs):
        """Get all objects.

        :param args: arguments for cls._scalars
        :param kwargs: arguments for cls._scalars
        :returns: scalars.all
        """
        return (cls._scalars(*args, **kwargs)).all()

    @classmethod
    def first(cls, *args, **kwargs):
        """Get first record.

        :param args: arguments for cls._scalars
        :param kwargs: arguments for cls._scalars
        :returns: record or None
        """
        return cls._scalars(*args, **kwargs).first()

    def update(self, **kwargs):
        """Update object.

        :param kwargs: new properties
        :returns: updated instance
        """
        for key, value in kwargs.items():
            setattr(self, key, value)
        db_session.flush()
        return self

    @classmethod
    def count(cls, *args, **kwargs):
        """Get record count.

        :param args: args
        :param kwargs: filter params
        :returns: count
        """
        query = select(func.count()).select_from(cls).where(*args).filter_by(**kwargs)
        return (db_session.execute(query)).scalar()
