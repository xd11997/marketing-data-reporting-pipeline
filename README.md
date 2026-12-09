# Marketing Data Integration & Reporting Automation

**Python | Pandas | ETL | Data Reconciliation | Power BI | DAX**

A lightweight reporting infrastructure reconstructed from a real-world business scenario using simulated data.

![Campaign Performance Dashboard](campaign_dashboard.png)

## 1. Business Problem

This project is based on a real-world reporting workflow from my previous professional experience, reconstructed using simulated data.

During a month-long promotional campaign for a multi-brand home appliance group, advertising data was collected daily from multiple agencies across different platforms and channels.

The project addresses two key business challenges:

- **Fragmented Campaign Data:** The client needed a unified view of advertising performance across brands, products, platforms, and channels to monitor overall campaign effectiveness, despite inconsistent data schemas and metric availability across agencies.

- **Operational Inefficiency:** Recurring manual data consolidation, daily submission checks, supplier follow-up, and weekly report preparation were time-consuming, creating a need for workflow automation.

To address these challenges, this project builds a lightweight reporting infrastructure combining Python ETL, rule-based submission monitoring, and interactive Power BI reporting.

## 2. About the Data

The dataset represents daily advertising performance across multiple brands, product categories, advertising platforms, and marketing channels.

| Attribute | Scale |
|---|---:|
| Source Workbooks | 8 |
| Source Sheets | 37 |
| Advertising Records | 10,076 |
| Standardized Fields | 21 |
| Brands | 2 |
| Product Categories | 5 |
| Advertising Platforms | 6 |
| Marketing Channels | 5 |
| Data Frequency | Daily |
| Campaign Duration | 4 weeks |

**Data Granularity:**

Date × Brand × Product Category × Product Model × Platform × Channel × Ad Tactic

**Data Characteristics:**

- Heterogeneous schemas and inconsistent field names across source workbooks.
- Platform-specific metrics and varying metric availability.
- Structural and unexpected missing values.
- Daily updates, delayed submissions, and historical revisions.

## 3. Solution Architecture

```mermaid
flowchart TD
    A["Raw Advertising Data<br/>8 Workbooks · 37 Sheets"] --> B["Python ETL Workflow"]
    B --> C["Data Cleaning & Transformation"]
    C --> D["Data Integration & Validation"]
    D --> E["Unified Campaign Dataset"]
    E --> F["Daily Submission Monitoring"]
    F --> G["Supplier Follow-up List"]
    E --> H["Power BI Semantic Model"]
    H --> I["DAX Measures"]
    I --> J["Interactive Campaign Dashboard"]
```

### Design Rationale

Python was selected to automate recurring data consolidation, schema alignment, and daily submission checks that previously required extensive manual work in Excel.

A single ETL execution generates two independent deliverables: a standardized BI-ready dataset and an actionable supplier follow-up list, eliminating the need to manually extract missing records from dashboards.

Power BI serves as the reporting layer, providing reusable KPI definitions and interactive campaign performance reporting.

### Technical Implementation

| Component | Implementation |
|---|---|
| Data Profiling | Schema inspection, missing value analysis, and duplicate checks |
| Data Cleaning | Schema mapping, data type standardization, and missing value handling |
| Data Transformation & Integration | Dimension enrichment, metric standardization, and multi-source data consolidation |
| Data Validation | Row count reconciliation, metric reconciliation, and business key validation |
| Daily Refresh | Reusable full-refresh workflow incorporating historical revisions and late-arriving records |
| Submission Monitoring | Rule-based detection of missing, unfilled, and incomplete records |
| BI Reporting | Power BI semantic model, 14 DAX measures, dynamic filtering, and hierarchical drill-down |

## 4. Results & Deliverables

### Interactive Power BI Dashboard

The dashboard supports:

- Daily and weekly campaign performance reporting.
- Six interactive filters covering time and business dimensions.
- Product, platform, and channel performance comparisons.
- Hierarchical drill-down from brand to advertising channel.
- 14 reusable DAX measures covering campaign funnels and advertising efficiency, including CTR, CVR, ROAS, CPM, CPC, CPE, and CPO.

### Supplier Follow-up List

The ETL workflow automatically identifies three types of potential submission issues:

| Issue Type | Description |
|---|---|
| Missing Record | An expected record has not been submitted |
| Unfilled Record | A record exists, but all expected metrics are missing |
| Incomplete Record | A record exists, but some expected metrics are missing |

The follow-up list identifies specific products, advertising tactics, missing metrics, and source workbooks, enabling targeted supplier follow-up.

### Business Value

- **Reporting Infrastructure:** Established a standardized and reusable data foundation for campaign reporting.
- **Operational Efficiency:** Automated repetitive data consolidation, schema alignment, and submission checks.
- **Data Reliability:** Applied reconciliation and validation to verify integrated data.
- **Business Visibility:** Enabled consistent performance reporting across brands, products, platforms, and channels.
- **Maintainability:** Validated data refresh without rebuilding existing KPI definitions or dashboard configurations.

## 5. Limitations & Next Steps

| Current Limitation | Potential Improvement |
|---|---|
| Previous-day records are used as the baseline for expected submissions, potentially generating false alerts when campaign schedules change. | Integrate campaign schedules to improve submission monitoring accuracy. |
| Source files are updated manually, and Power BI refresh is manually triggered. | Automate source ingestion and scheduled BI refreshes. |
| Metric definitions and availability vary across advertising platforms. | Establish standardized metric definitions and reporting requirements with suppliers. |

**Project Scope:**

- All campaign data is simulated.
- Brand names are anonymized, and advertising platform names are localized in the dashboard.
- Monetary values are denominated in CNY.
- The project focuses on data integration, reporting infrastructure, and operational automation rather than causal attribution or campaign optimization.

## 6. How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the ETL workflow:

```bash
python campaign_etl.py --report-date 2023-06-18
```

The reporting date can be adjusted to simulate different daily submission monitoring scenarios.

### Output Files

| File | Purpose |
|---|---|
| unified_campaign_data.xlsx | Standardized dataset for downstream BI reporting |
| supplier_followup_list.xlsx | Potential missing or incomplete submissions requiring supplier confirmation |