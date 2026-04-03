"""
Excel Export Module - Generates Excel reports with DNS scan results
"""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from typing import Dict, Any, List
import io
import config


class ExcelExporter:
    """Export DNS scan results to Excel (.xlsx) format"""

    def __init__(self):
        """Initialize Excel Exporter"""
        self.workbook = Workbook()
        # Remove default sheet
        if "Sheet" in self.workbook.sheetnames:
            del self.workbook["Sheet"]

    def _style_header(self, sheet, row=1):
        """
        Apply styling to header row

        Args:
            sheet: Worksheet to style
            row: Row number of header (default: 1)
        """
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=11)
        alignment = Alignment(horizontal="center", vertical="center")

        for cell in sheet[row]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = alignment

    def _auto_size_columns(self, sheet):
        """
        Auto-size columns based on content

        Args:
            sheet: Worksheet to resize
        """
        for column in sheet.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)

            for cell in column:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass

            adjusted_width = min(max_length + 2, 100)  # Cap at 100
            sheet.column_dimensions[column_letter].width = adjusted_width

    def _add_border(self, sheet):
        """
        Add borders to all cells with data

        Args:
            sheet: Worksheet to add borders to
        """
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for row in sheet.iter_rows():
            for cell in row:
                if cell.value is not None:
                    cell.border = thin_border

    def create_summary_sheet(self, domain: str, total_subdomains: int, total_records: int,
                            scan_time: str, record_counts: Dict[str, int]):
        """
        Create summary sheet with scan overview

        Args:
            domain: Scanned domain
            total_subdomains: Total number of subdomains discovered
            total_records: Total number of DNS records found
            scan_time: Timestamp of scan
            record_counts: Dictionary of record counts per type
        """
        sheet = self.workbook.create_sheet("Summary", 0)

        # Title
        sheet['A1'] = "VoidDNS Scan Report"
        sheet['A1'].font = Font(bold=True, size=16, color="366092")
        sheet.merge_cells('A1:B1')

        # Scan information
        sheet['A3'] = "Domain:"
        sheet['B3'] = domain
        sheet['A4'] = "Scan Date:"
        sheet['B4'] = scan_time
        sheet['A5'] = "Total Subdomains:"
        sheet['B5'] = total_subdomains
        sheet['A6'] = "Total Records:"
        sheet['B6'] = total_records

        # Make labels bold
        for row in range(3, 7):
            sheet[f'A{row}'].font = Font(bold=True)

        # Record type breakdown
        sheet['A8'] = "Record Type Breakdown"
        sheet['A8'].font = Font(bold=True, size=12)

        sheet['A9'] = "Record Type"
        sheet['B9'] = "Count"
        self._style_header(sheet, row=9)

        row = 10
        for record_type, count in sorted(record_counts.items()):
            sheet[f'A{row}'] = record_type
            sheet[f'B{row}'] = count
            row += 1

        self._auto_size_columns(sheet)
        self._add_border(sheet)

    def create_record_sheet(self, record_type: str, records: List[Dict[str, Any]]):
        """
        Create a sheet for a specific DNS record type

        Args:
            record_type: Type of DNS record
            records: List of record dictionaries
        """
        if not records:
            return  # Don't create empty sheets

        sheet = self.workbook.create_sheet(record_type)

        # Determine columns based on record type
        if record_type == "A" or record_type == "AAAA":
            headers = ["Subdomain", "Name", "TTL", "IP Address"]
            columns = ["subdomain", "name", "ttl", "value"]

        elif record_type == "MX":
            headers = ["Subdomain", "Name", "TTL", "Priority", "Mail Server"]
            columns = ["subdomain", "name", "ttl", "priority", "value"]

        elif record_type == "SOA":
            headers = ["Subdomain", "Name", "TTL", "MNAME", "RNAME", "Serial", "Refresh", "Retry", "Expire", "Minimum"]
            columns = ["subdomain", "name", "ttl", "mname", "rname", "serial", "refresh", "retry", "expire", "minimum"]

        elif record_type == "SRV":
            headers = ["Subdomain", "Name", "TTL", "Priority", "Weight", "Port", "Target"]
            columns = ["subdomain", "name", "ttl", "priority", "weight", "port", "target"]

        elif record_type == "CAA":
            headers = ["Subdomain", "Name", "TTL", "Flags", "Tag", "Value"]
            columns = ["subdomain", "name", "ttl", "flags", "tag", "value"]

        elif record_type == "NAPTR":
            headers = ["Subdomain", "Name", "TTL", "Order", "Preference", "Flags", "Service", "Regexp", "Replacement"]
            columns = ["subdomain", "name", "ttl", "order", "preference", "flags", "service", "regexp", "replacement"]

        elif record_type == "DS":
            headers = ["Subdomain", "Name", "TTL", "Key Tag", "Algorithm", "Digest Type", "Digest"]
            columns = ["subdomain", "name", "ttl", "key_tag", "algorithm", "digest_type", "digest"]

        elif record_type == "SSHFP":
            headers = ["Subdomain", "Name", "TTL", "Algorithm", "FP Type", "Fingerprint"]
            columns = ["subdomain", "name", "ttl", "algorithm", "fp_type", "fingerprint"]

        else:
            # Generic format for other record types
            headers = ["Subdomain", "Name", "TTL", "Value"]
            columns = ["subdomain", "name", "ttl", "value"]

        # Write headers
        for col_num, header in enumerate(headers, start=1):
            sheet.cell(row=1, column=col_num, value=header)

        self._style_header(sheet, row=1)

        # Write records
        row = 2
        for record in records:
            for col_num, col_key in enumerate(columns, start=1):
                value = record.get(col_key, "")
                sheet.cell(row=row, column=col_num, value=value)
            row += 1

        self._auto_size_columns(sheet)
        self._add_border(sheet)

    def create_errors_sheet(self, errors: List[Dict[str, Any]]):
        """
        Create a sheet for errors encountered during scan

        Args:
            errors: List of error dictionaries
        """
        if not errors:
            return  # Don't create empty sheet

        sheet = self.workbook.create_sheet("Errors")

        # Headers
        headers = ["Domain", "Record Type", "Error", "Details"]
        for col_num, header in enumerate(headers, start=1):
            sheet.cell(row=1, column=col_num, value=header)

        self._style_header(sheet, row=1)

        # Write errors
        row = 2
        for error in errors:
            sheet.cell(row=row, column=1, value=error.get("domain", ""))
            sheet.cell(row=row, column=2, value=error.get("type", ""))
            sheet.cell(row=row, column=3, value=error.get("error", ""))
            sheet.cell(row=row, column=4, value=error.get("detail", ""))
            row += 1

        self._auto_size_columns(sheet)
        self._add_border(sheet)

    def export_scan_results(self, scan_results: Dict[str, Any], domain: str) -> bytes:
        """
        Export complete scan results to Excel format

        Args:
            scan_results: Complete scan results dictionary
            domain: Scanned domain

        Returns:
            Excel file as bytes
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Count total records and by type
        total_records = 0
        record_counts = {}

        for subdomain_data in scan_results.get("results", []):
            for record_type, records in subdomain_data.get("records", {}).items():
                count = len(records)
                total_records += count
                record_counts[record_type] = record_counts.get(record_type, 0) + count

        # Create summary sheet
        self.create_summary_sheet(
            domain=domain,
            total_subdomains=scan_results.get("total_subdomains", 0),
            total_records=total_records,
            scan_time=timestamp,
            record_counts=record_counts
        )

        # Collect all records by type
        records_by_type = {}

        for subdomain_data in scan_results.get("results", []):
            for record_type, records in subdomain_data.get("records", {}).items():
                if record_type not in records_by_type:
                    records_by_type[record_type] = []
                records_by_type[record_type].extend(records)

        # Create a sheet for each record type
        for record_type in config.DNS_RECORD_TYPES:
            if record_type in records_by_type:
                self.create_record_sheet(record_type, records_by_type[record_type])

        # Collect all errors
        all_errors = []
        for subdomain_data in scan_results.get("results", []):
            all_errors.extend(subdomain_data.get("errors", []))

        # Create errors sheet
        self.create_errors_sheet(all_errors)

        # Save to bytes
        excel_buffer = io.BytesIO()
        self.workbook.save(excel_buffer)
        excel_buffer.seek(0)

        return excel_buffer.getvalue()

    @staticmethod
    def generate_filename(domain: str) -> str:
        """
        Generate filename for Excel export

        Args:
            domain: Domain name

        Returns:
            Formatted filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return config.EXCEL_FILENAME_TEMPLATE.format(domain=domain, timestamp=timestamp)
