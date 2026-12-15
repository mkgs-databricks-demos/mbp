-- Fixture: native Power BI import output (metric view DDL and a UC relationship), B31.
CREATE OR REPLACE VIEW sales_db.semantic.customers
WITH METRICS
LANGUAGE YAML
AS $$
version: 1.1
source: sales_db.dbo.dim_customer
dimensions:
  - name: Customer Key
    expr: customer_key
  - name: Region
    expr: region
measures:
  - name: Customer Count
    expr: COUNT(DISTINCT customer_key)
$$;

ALTER VIEW sales_db.semantic.sales_orders ADD CONSTRAINT orders_to_customers MANY TO ONE
  RELATIONSHIP TO sales_db.semantic.customers USING (`Customer Key`);
