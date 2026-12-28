# Data Quality and Cleaning Report

## 1. Dataset Overview

The project uses the Brazilian E-Commerce Public Dataset by Olist.

The raw dataset contains nine CSV files covering customers, orders, products, sellers, payments, reviews, and geolocation.

## 2. Data Quality Findings

| Dataset | Rows | Missing Values | Initial Finding |
|---|---:|---:|---|
| Customers | 99,441 | 0 | No issues detected |
| Geolocation | 1,000,163 | 0 | 261,831 exact duplicate rows |
| Orders | 99,441 | 4,908 | Missing timestamps |
| Order Items | 112,650 | 0 | No issues detected |
| Order Payments | 103,886 | 0 | Zero-value payments investigated |
| Order Reviews | 99,224 | 145,903 | Missing optional review text |
| Products | 32,951 | 2,448 | Missing product attributes |
| Sellers | 3,095 | 0 | No issues detected |
| Category Translation | 71 | 0 | No issues detected |

*Missing-value counts represent individual missing cells, not necessarily the number of affected records.*

## 3. Cleaning Decisions

### Geolocation
- Removed 261,831 exact duplicate rows.
- Preserved repeated ZIP codes because different coordinates can exist within the same ZIP code.

### Orders
- Converted date columns into datetime format.
- Preserved missing timestamps because some are expected for orders that were not delivered or completed.

### Reviews
- Preserved all review records.
- Did not delete repeated review IDs because they were associated with multiple orders.
- Preserved missing review titles and comments because written feedback is optional.

### Products
- Preserved missing product attributes.
- Did not invent missing descriptions, dimensions, or categories.

### Payments
- Preserved zero-value payments and undefined payment types.
- Investigated payment discrepancies without modifying original payment values.

## 4. Validation Results

All validation checks passed:

- All nine processed datasets matched their expected row counts.
- No exact duplicate geolocation rows remained.
- All eight checked date columns contained zero invalid date values.
- No unexpected row loss was detected.

## 5. Data Integrity

- Original raw datasets were not modified.
- Processed datasets were saved separately.
- Cleaning decisions were conservative to avoid removing potentially valid business records.

## 6. Conclusion

The datasets have undergone initial cleaning and validation. The processed data is ready for the next stage of analysis, including SQL-based business analysis and dashboard development.