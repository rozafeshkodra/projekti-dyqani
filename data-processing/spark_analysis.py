from pyspark.sql import SparkSession
from pyspark.sql.functions import col,count, sum, to_date, current_date, date_add

spark=SparkSession.builder \
    .appName("FoodShopManagementSystem") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

print("\nAPACHE SPARK - FOOD SHOP MANAGEMENT SYSTEM")

products_df=spark.read.csv("cleaned_products.csv", header=True, inferSchema=True)
stock_df=spark.read.csv("cleaned_stock_batches.csv", header=True, inferSchema=True)

print("\nProducts DataFrame:")
products_df.show()

print("\nStock Batches DataFrame:")
stock_df.show()

total_products=products_df.count()
print("\nTotal Products:", total_products)

print("\nProducts by Category:")
products_by_category=products_df.groupBy("categoryId").agg(count("id").alias("total_products"))
products_by_category.show()

print("\nTotal Stock Quantity:")
total_stock=stock_df.agg(sum("quantity").alias("total_stock"))
total_stock.show()

print("\nStock Quantity by Product:")
stock_by_product=stock_df.groupBy("productId").agg(sum("quantity").alias("total_quantity"))
stock_by_product.show()

stock_df=stock_df.withColumn("expiryDate", to_date(col("expiryDate")))
print("\nExpired Stock Batches:")
expired_batches=stock_df.filter(col("expiryDate")<current_date())
expired_batches.show()

print("\nProducts Expiring Within 7 Days:")
expiring_batches=stock_df.filter(
    (col("expiryDate")>=current_date()) &
    (col("expiryDate")<=date_add(current_date(),7))
)
expiring_batches.show()

spark.stop()
print("\nApache Spark Analysis Completed Successfully!")