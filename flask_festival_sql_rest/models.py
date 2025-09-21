from sqlalchemy import Column, Integer, String, Text, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship, backref
from db import Base
from datetime import datetime

class User(Base):
    __tablename__ = "user"
    id_user = Column(Integer, primary_key=True, autoincrement=True)
    password = Column(String(20), nullable=False)
    username = Column(String(50), nullable=False)
    full_name = Column(String(50), nullable=False)
    role = Column(Enum('Artist','Organizer','Staff','Visitor', name='role_enum'))

    artist   = relationship("Artist",   uselist=False, back_populates="user")
    organizer= relationship("Organizer",uselist=False, back_populates="user")
    staff    = relationship("Staff",    uselist=False, back_populates="user")
    visitor  = relationship("Visitor",  uselist=False, back_populates="user")

class Artist(Base):
    __tablename__ = "artist"
    id_artist = Column(Integer, primary_key=True, autoincrement=True)
    id_user   = Column(Integer, ForeignKey("user.id_user"))
    user      = relationship("User", back_populates="artist")
    performances = relationship("Performance", back_populates="artist")

class Organizer(Base):
    __tablename__ = "organizer"
    id_organizer = Column(Integer, primary_key=True, autoincrement=True)
    id_user      = Column(Integer, ForeignKey("user.id_user"))
    user         = relationship("User", back_populates="organizer")

class Staff(Base):
    __tablename__ = "staff"
    id_staff = Column(Integer, primary_key=True, autoincrement=True)
    id_user  = Column(Integer, ForeignKey("user.id_user"))
    user     = relationship("User", back_populates="staff")
    performances = relationship("Performance", back_populates="staff_rel")

class Visitor(Base):
    __tablename__ = "visitor"
    id_visitor = Column(Integer, primary_key=True, autoincrement=True)
    id_user    = Column(Integer, ForeignKey("user.id_user"))
    user       = relationship("User", back_populates="visitor")

class Festival(Base):
    __tablename__ = "festival"
    id_festival    = Column(Integer, primary_key=True, autoincrement=True)
    creation_date  = Column(DateTime, default=datetime.utcnow)
    festival_name  = Column(String(20), nullable=False, unique=True)
    description    = Column(Text, nullable=False)
    festival_date  = Column(Integer)
    venue          = Column(String(20), nullable=False)
    festival_states= Column(Enum(
        'a.CREATED','b.SUBMISSION,','c. ASSIGNMENT','d.REVIEW',
        'e.SCHEDULING','f.FINAL_SUBMISSION','g.DECISION','h.ANNOUNCED',
        name='festival_states_enum'
    ))
    id_organizer   = Column(Integer, ForeignKey("user.id_user"))

    organizer_user = relationship(
        "User",
        foreign_keys=[id_organizer],
        backref=backref("festivals", lazy="dynamic")
    )

class Performance(Base):
    __tablename__ = "performance"
    id_performance = Column(Integer, primary_key=True, autoincrement=True)
    creation_date  = Column(DateTime, default=datetime.utcnow)
    performance_name = Column(String(20), nullable=False, unique=True)
    description      = Column(Text, nullable=False)
    genre            = Column(String(20), nullable=False)
    duration         = Column(Integer, nullable=False)
    band_members     = Column(Text, nullable=False)
    role = Column(Enum(
        'a.CREATED','b.SUBMITTED','c.REVIEWED','d.REJECTED','e.APPROVED','f.SCHEDULED',
        name='perf_role_enum'
    ))
    id_artist = Column(Integer, ForeignKey("artist.id_artist"))
    id_staff  = Column(Integer, ForeignKey("staff.id_staff"))

    artist   = relationship("Artist", back_populates="performances")
    staff_rel= relationship("Staff",  back_populates="performances")

