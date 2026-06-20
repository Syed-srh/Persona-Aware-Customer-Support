# Data Export Guide

## Export Formats
CloudSync Pro supports data export in:
- CSV (tabular data)
- JSON (structured data with metadata)
- PDF (reports and dashboards)

## Self-Service Export
1. Go to Settings > Data Management > Export
2. Select data types to export (files, metadata, activity logs)
3. Choose format and date range
4. Click "Request Export"
5. Download link emailed within 1-4 hours depending on data volume

## Export Limits
- Starter: 1 export per day, max 5 GB
- Professional: 5 exports per day, max 50 GB
- Enterprise: Unlimited exports, max 500 GB per export

## API Export
Use the Export API for programmatic exports:
```
POST /api/v2/exports
{
  "format": "json",
  "data_types": ["files", "metadata"],
  "date_from": "2024-01-01",
  "date_to": "2024-12-31"
}
```

## GDPR Data Portability
EU customers can request full data portability export under GDPR Article 20. Submit request via Privacy Center. Response within 30 days.

## Export Retention
Export files are available for download for 7 days, then automatically deleted.
