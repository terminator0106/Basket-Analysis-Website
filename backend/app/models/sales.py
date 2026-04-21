from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.core.database import Base


class DimProduct(Base):
    __tablename__ = "dim_product"

    product_id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(255), nullable=False)
    category = Column(String(255), nullable=True)

    facts = relationship("FactSales", back_populates="product")


class DimCustomer(Base):
    __tablename__ = "dim_customer"

    customer_id = Column(Integer, primary_key=True, autoincrement=True)
    customer_name = Column(String(255), nullable=False)

    facts = relationship("FactSales", back_populates="customer")


class DimTime(Base):
    __tablename__ = "dim_time"

    time_id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    month = Column(Integer, nullable=False)
    year = Column(Integer, nullable=False)

    facts = relationship("FactSales", back_populates="time")


class DimLocation(Base):
    __tablename__ = "dim_location"

    location_id = Column(Integer, primary_key=True, autoincrement=True)
    country = Column(String(255), nullable=False)
    city = Column(String(255), nullable=True)

    facts = relationship("FactSales", back_populates="location")


class FactSales(Base):
    __tablename__ = "fact_sales"

    sales_id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(String(255), nullable=False, index=True)

    product_id = Column(Integer, ForeignKey("dim_product.product_id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("dim_customer.customer_id"), nullable=False)
    time_id = Column(Integer, ForeignKey("dim_time.time_id"), nullable=False)
    location_id = Column(Integer, ForeignKey("dim_location.location_id"), nullable=False)

    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)

    product = relationship("DimProduct", back_populates="facts")
    customer = relationship("DimCustomer", back_populates="facts")
    time = relationship("DimTime", back_populates="facts")
    location = relationship("DimLocation", back_populates="facts")


# Backwards-compatible aliases (avoid breaking imports in other modules)
ProductDim = DimProduct
CustomerDim = DimCustomer
TimeDim = DimTime
LocationDim = DimLocation
SalesFact = FactSales
