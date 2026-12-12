import great_expectations as gx
import pandas as pd

validation_results=[]

def save_validation_result(table_name, expectation, result):

    validation_results.append({
        "table": table_name,
        "expectation": expectation.expectation_type,
        "result": "PASSED" if result.success else "FAILED"
    })

    print(expectation.expectation_type,
          "->",
          "PASSED" if result.success else "FAILED"
    )

def validate_stock_batches(stock_batches):

    context = gx.get_context()

    data_source = context.data_sources.add_pandas(
        name="stock_batches_source"
    )

    data_asset = data_source.add_dataframe_asset(
        name="stock_batches"
    )

    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "stock_batches_batch"
    )

    batch = batch_definition.get_batch(
        batch_parameters={"dataframe": stock_batches}
    )

    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="productId"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="quantity"
        ),
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="quantity",
            min_value=0
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="expiryDate"
        ),
        gx.expectations.ExpectCompoundColumnsToBeUnique(
            column_list=["productId", "quantity", "expiryDate"]
        )
    ]

    print("\nGREAT EXPECTATIONS VALIDATION RESULTS")

    for expectation in expectations:

        result = batch.validate(expectation)

        save_validation_result("Stock Batches", expectation, result)

def validate_products(products):

    context = gx.get_context()

    data_source = context.data_sources.add_pandas(
        name="products_source"
    )

    data_asset = data_source.add_dataframe_asset(
        name="products"
    )

    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "products_batch"
    )

    batch = batch_definition.get_batch(
        batch_parameters={"dataframe": products}
    )

    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="name"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="name"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="categoryId"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="supplierId"
        )
    ]

    print("\nPRODUCTS VALIDATION RESULTS")

    for expectation in expectations:

        result = batch.validate(expectation)

        save_validation_result("Products", expectation, result)

def validate_categories(categories):

    context = gx.get_context()

    data_source = context.data_sources.add_pandas(
        name="categories_source"
    )

    data_asset = data_source.add_dataframe_asset(
        name="categories"
    )

    batch_definition = data_asset.add_batch_definition_whole_dataframe(
        "categories_batch"
    )

    batch = batch_definition.get_batch(
        batch_parameters={"dataframe": categories}
    )

    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="name"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="name"
        )
    ]

    print("\nCATEGORIES VALIDATION RESULTS")

    for expectation in expectations:

        result = batch.validate(expectation)

        save_validation_result("Categories", expectation, result)

def validate_suppliers(suppliers):

    context=gx.get_context()

    data_source=context.data_sources.add_pandas(
        name="suppliers_source"
    )

    data_asset=data_source.add_dataframe_asset(
        name="suppliers"
    )

    batch_definition=data_asset.add_batch_definition_whole_dataframe(
        "suppliers_batch"
    )

    batch=batch_definition.get_batch(
        batch_parameters={"dataframe": suppliers}
    )

    expectations = [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="name"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="name"
        )
    ]
    print("\nSUPPLIERS VALIDATION RESULTS")

    for expectation in expectations:
        result=batch.validate(expectation)

        save_validation_result("Suppliers", expectation, result)

def validate_expiry_alerts(expiry_alerts):

    context=gx.get_context()

    data_source=context.data_sources.add_pandas(
        name="expiry_alerts_source"
    )

    data_asset=data_source.add_dataframe_asset(
        name="expiry_alerts"
    )

    batch_definition=data_asset.add_batch_definition_whole_dataframe(
        "expiry_alerts_batch"
    )

    batch=batch_definition.get_batch(
        batch_parameters={"dataframe":expiry_alerts}
    )

    expectations= [
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToBeUnique(
            column="id"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="stockBatchId"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="message"
        ),
        gx.expectations.ExpectColumnValuesToNotBeNull(
            column="createdAt"
        ),
        gx.expectations.ExpectColumnValuesToBeInSet(
            column="status",
            value_set=["READ","UNREAD"]
        )
    ]
    print("\nEXPIRY ALERTS VALIDATION RESULTS")

    for expectation in expectations:
        result=batch.validate(expectation)

        save_validation_result("Expiry Alerts", expectation, result)

def export_validation_report():

    report=pd.DataFrame(validation_results)

    report.to_csv(
        "validation_report.csv",
        index=False
    )
    print("\nValidation report exported successfully!")

def validate_relationships(products, categories, suppliers, stock_batches, expiry_alerts):
    print("\nRELATIONSHIP VALIDATION RESULTS")

    checks=[
        (
            "Stock Batches",
            "productId references existing Product",
            stock_batches["productId"].isin(products["id"]).all()
        ),
        (
            "Products",
            "categoryId references existing Category",
            products["categoryId"].isin(categories["id"]).all()
        ),
        (
            "Products",
            "supplierId references existing Supplier",
            products["supplierId"].isin(suppliers["id"]).all()
        ),
        (
            "Expiry Alerts",
            "stockBatchId references existing StockBatch",
            expiry_alerts["stockBatchId"].isin(stock_batches["id"]).all()
        )
    ]

    for table_name, check_name, passed in checks:
        result = "PASSED" if passed else "FAILED"

        validation_results.append({
            "table": table_name,
            "expectation": check_name,
            "result": result
        })

        print(check_name, "->", result)