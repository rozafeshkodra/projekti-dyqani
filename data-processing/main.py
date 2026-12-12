import os
from pathlib import Path
from sqlalchemy import create_engine, text
from data_validation import validate_stock_batches, validate_products, validate_categories, validate_suppliers,validate_expiry_alerts, validate_relationships, export_validation_report

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

project_folder = Path(__file__).resolve().parent.parent
env_path=project_folder / "backend" / ".env"

load_dotenv(env_path)

database_url=os.getenv("DATABASE_URL")

if not database_url:
    raise ValueError("DATABASE_URL was not found!")

url=make_url(database_url)

url = url.set(
    drivername="postgresql+psycopg2",
    query={
        key: value for key, value in url.query.items() if key != "schema"
    }
)
print("Database driver:", url.drivername)
engine=create_engine(url)

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        )

        database_name = result.scalar()

        print("Database connection successful!")
        print("Connected database:", database_name)

        products = pd.read_sql(
            "SELECT * FROM \"Product\"",
            connection
        )

        categories=pd.read_sql(
            'SELECT * FROM "Category"',
            connection
        )

        stock_batches = pd.read_sql(
            'SELECT * FROM "StockBatch"',
            connection
        )

        suppliers=pd.read_sql(
            'SELECT * FROM "Supplier"',
            connection
        )

        expiry_alerts=pd.read_sql(
            'SELECT * FROM "ExpiryAlert"',
            connection
        )

        validate_stock_batches(stock_batches)
        validate_products(products)
        validate_categories(categories)
        validate_suppliers(suppliers)
        validate_expiry_alerts(expiry_alerts)
        validate_relationships(products, categories, suppliers, stock_batches, expiry_alerts)
        export_validation_report()

        print("\nStock Batches DataFrame:")
        print(stock_batches)

        print("\nCategories DataFrame:")
        print(categories)

        print("\nProducts DataFrame:")
        print(products)

        print("\nSuppliers DataFrame:")
        print(suppliers)

        print("\nExpiry Alerts DataFrame:")
        print(expiry_alerts)

        print("\nTotal products:", len(products))

        category_analysis=products.groupby("categoryId").agg(
            total_products=("id","count")
        ).reset_index()

        print("\nProducts by Category:")
        print(category_analysis)

        stock_analysis = stock_batches.groupby("productId").agg(
            total_quantity=("quantity", "sum")
        ).reset_index()

        print("\nStock Quantity by Product:")
        print(stock_analysis)

        stock_with_products = stock_batches.merge(
            products,
            left_on="productId",
            right_on="id",
            suffixes=("", "_product")
        )

        print("\nStock Batches with Product Names:")
        print(stock_with_products[["productId", "name", "quantity", "expiryDate"]])

        stock_with_products["expiryDate"] = pd.to_datetime(
            stock_with_products["expiryDate"]
        )

        today = pd.Timestamp.today().normalize()

        expired_products = stock_with_products[
            stock_with_products["expiryDate"] < today
        ]

        print("\nExpired Stock Batches:")
        print(expired_products[["name", "quantity", "expiryDate"]])

        print("\nTotal Expired Stock Batches:", len(expired_products))

        expired_products.to_csv(
            "expired_products.csv",
            index=False
        )

        print("\nExpired products exported successfully!")

        expiring_soon=stock_with_products[
            (stock_with_products["expiryDate"] >= today) &
            (stock_with_products["expiryDate"] <= today+pd.Timedelta(days=7))
        ]

        print("\nProducts Expiring Within 7 Days:")
        print(expiring_soon[["name","quantity","expiryDate"]])
        print("\nTotal Batches Expiring Within 7 Days:", len(expiring_soon))

        stock_with_products["status"]="Valid"

        stock_with_products.loc[
            stock_with_products["expiryDate"]<today,
            "status"
        ]="Expired"

        stock_with_products.loc[
            (stock_with_products["expiryDate"] >= today) &
            (stock_with_products["expiryDate"] <= today + pd.Timedelta(days=7)),
            "status"
        ]="Expiring Soon"

        status_analysis=stock_with_products.groupby("status").agg(
            total_batches=("id","count"),
            total_quantity=("quantity","sum")
        ).reset_index()

        print("\nStock Status Analysis:")
        print(status_analysis)

        status_analysis.to_csv(
            "stock_status_analysis.csv",
            index=False
        )

        print("\nStock status analysis exported successfully!")

        products_with_categories=products.merge(
            categories,
            left_on="categoryId",
            right_on="id",
            suffixes=("","_category")
        )

        print("\nProducts with Category Names:")
        print(products_with_categories[["id","name","categoryId","name_category"]])

        print("\nData Validation:")
        print("Missing values:")
        print(products.isnull().sum())

        print("\nStock Batches Missing Values:")
        print(stock_batches.isnull().sum())

        print("\nStock Batches with Negative Quantities:")
        negative_stock = stock_batches[
            stock_batches["quantity"] < 0
        ]

        print(negative_stock)

        print("\nTotal Negative Stock Batches:", len(negative_stock))

        duplicate_batches = stock_batches.duplicated(
            subset=["productId", "quantity", "expiryDate"]
        )

        print("\nDuplicate Stock Batches:")
        print(stock_batches[duplicate_batches])

        print("\nTotal Duplicate Stock Batches:", duplicate_batches.sum())

        print("\nDuplicate products:")
        print(products.duplicated(subset=["name"]).sum())

        cleaned_products=products.dropna()

        cleaned_products=cleaned_products.drop_duplicates(
            subset=["name"]
        )

        print("\nCleaned Products DataFrame:")
        print(cleaned_products)

        print("\nProducts after cleaning:", len(cleaned_products))

        cleaned_products.to_csv(
            "cleaned_products.csv",
            index=False
        )

        print("\nCleaned products exported successfully!")

        cleaned_stock_batches = stock_batches.dropna()

        cleaned_stock_batches = cleaned_stock_batches.drop_duplicates(
            subset=["productId", "quantity", "expiryDate"]
        )

        cleaned_stock_batches.to_csv(
            "cleaned_stock_batches.csv",
            index=False
        )

        print("\nCleaned stock batches exported successfully!")

except Exception as error:
    print("Database connection failed!")
    print(error)

finally:
    engine.dispose()