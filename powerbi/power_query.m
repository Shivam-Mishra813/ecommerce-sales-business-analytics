// Har query ke liye: Home > New Source > Blank Query > Advanced Editor mein paste karein.
// Pehle parameter banayein: Manage Parameters > New > Name: DataFolder, Type: Text,
// Value: data/processed folder ka poora path, aakhir mein \ ke saath

// ===== Query name: customers =====
let
  Source = Csv.Document(File.Contents(DataFolder & "customers.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source),
  Types = Table.TransformColumnTypes(Headers, {{"customer_id", type text}, {"customer_segment", type text}, {"city", type text}, {"state", type text}}, "en-US")
in Types

// ===== Query name: products =====
let
  Source = Csv.Document(File.Contents(DataFolder & "products.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source),
  Types = Table.TransformColumnTypes(Headers, {{"product_id", type text}, {"product_name", type text}, {"category", type text}, {"subcategory", type text}, {"unit_price", type number}, {"cost_price", type number}}, "en-US")
in Types

// ===== Query name: orders =====
let
  Source = Csv.Document(File.Contents(DataFolder & "orders.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source),
  Types = Table.TransformColumnTypes(Headers, {{"order_id", type text}, {"customer_id", type text}, {"order_date", type date}, {"payment_method", type text}, {"order_status", type text}}, "en-US")
in Types

// ===== Query name: order_details =====
let
  Source = Csv.Document(File.Contents(DataFolder & "order_details.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source),
  Types = Table.TransformColumnTypes(Headers, {{"order_id", type text}, {"product_id", type text}, {"quantity", Int64.Type}, {"unit_price", type number}, {"discount", type number}, {"cost_price", type number}, {"revenue", type number}, {"cost", type number}, {"profit", type number}}, "en-US")
in Types

// ===== Query name: rfm =====
let
  Source = Csv.Document(File.Contents(DataFolder & "rfm.csv"), [Delimiter=",", Encoding=65001]),
  Headers = Table.PromoteHeaders(Source),
  Types = Table.TransformColumnTypes(Headers, {{"customer_id", type text}, {"frequency", Int64.Type}, {"monetary", type number}, {"recency", Int64.Type}, {"r", Int64.Type}, {"f", Int64.Type}, {"m", Int64.Type}, {"segment", type text}}, "en-US")
in Types
