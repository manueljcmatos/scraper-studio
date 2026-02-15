"""Export scraping results to CSV, JSON, and Excel formats."""

import csv
import io
import json
from typing import Any, Dict, List

from flask import Response


class Exporter:
    """Handles exporting scraped data to multiple formats."""

    SUPPORTED_FORMATS = ("json", "csv", "excel")

    def export(self, data: List[Dict[str, Any]], fmt: str = "json") -> Response:
        """
        Export data in the requested format.

        Args:
            data: List of row dicts to export.
            fmt: One of 'json', 'csv', 'excel'.

        Returns:
            A Flask Response with appropriate content type and headers.
        """
        fmt = fmt.lower()
        if fmt == "csv":
            return self._to_csv(data)
        elif fmt == "excel":
            return self._to_excel(data)
        else:
            return self._to_json(data)

    # ------------------------------------------------------------------
    # Format-specific exporters
    # ------------------------------------------------------------------

    @staticmethod
    def _to_json(data: List[Dict[str, Any]]) -> Response:
        """Export data as a JSON file download."""
        content = json.dumps(data, indent=2, ensure_ascii=False)
        return Response(
            content,
            mimetype="application/json",
            headers={"Content-Disposition": "attachment; filename=scraped_data.json"},
        )

    @staticmethod
    def _to_csv(data: List[Dict[str, Any]]) -> Response:
        """Export data as a CSV file download."""
        if not data:
            return Response(
                "",
                mimetype="text/csv",
                headers={"Content-Disposition": "attachment; filename=scraped_data.csv"},
            )

        output = io.StringIO()
        fieldnames = list(data[0].keys())
        writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in data:
            writer.writerow(row)

        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=scraped_data.csv"},
        )

    @staticmethod
    def _to_excel(data: List[Dict[str, Any]]) -> Response:
        """Export data as an Excel (.xlsx) file download."""
        try:
            from openpyxl import Workbook
        except ImportError:
            return Response(
                json.dumps({"error": "openpyxl is not installed"}),
                status=500,
                mimetype="application/json",
            )

        wb = Workbook()
        ws = wb.active
        ws.title = "Scraped Data"

        if not data:
            buf = io.BytesIO()
            wb.save(buf)
            buf.seek(0)
            return Response(
                buf.getvalue(),
                mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": "attachment; filename=scraped_data.xlsx"},
            )

        # Header row
        headers = list(data[0].keys())
        ws.append(headers)

        # Style the header
        from openpyxl.styles import Font, PatternFill

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")
        for col_idx, _ in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx)
            cell.font = header_font
            cell.fill = header_fill

        # Data rows
        for row in data:
            ws.append([row.get(h, "") for h in headers])

        # Auto-size columns (approximate)
        for col_idx, header in enumerate(headers, 1):
            max_len = len(header)
            for row in data:
                val = str(row.get(header, ""))
                max_len = max(max_len, len(val))
            ws.column_dimensions[chr(64 + col_idx) if col_idx <= 26 else "A"].width = min(max_len + 4, 60)

        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)

        return Response(
            buf.getvalue(),
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=scraped_data.xlsx"},
        )
