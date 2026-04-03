# VoidDNS - DNS Scanner & Subdomain Discovery Tool

A full-stack web application that performs comprehensive DNS scanning with subdomain discovery and exports results to Excel format.

## 🚀 Features

- **Comprehensive DNS Scanning**: Query 19 different DNS record types (A, AAAA, MX, NS, TXT, CAA, SOA, CNAME, SRV, DS, DNSKEY, NAPTR, TLSA, LOC, SSHFP, SPF, CERT, HINFO, RP)
- **Subdomain Discovery**:
  - Certificate Transparency logs via crt.sh
  - Wordlist-based brute force with 100+ common subdomains
- **Wildcard Detection**: Automatically detects and filters wildcard DNS to avoid false positives
- **Excel Export**: Professional Excel reports with:
  - Summary sheet with scan statistics
  - Separate sheets for each DNS record type
  - Error tracking sheet
  - Formatted, color-coded, and auto-sized columns
- **Asynchronous Performance**: Concurrent DNS queries for maximum speed
- **Clean Web Interface**: Simple, aesthetically pleasing UI
- **Configurable DNS Resolver**: Option to specify custom DNS resolver

## 📁 Project Structure

```
voiddns/
├── main.py                          # FastAPI application entry point
├── config.py                        # Configuration settings
├── requirements.txt                 # Python dependencies
├── README.md                        # Documentation (this file)
├── scanner/
│   ├── __init__.py
│   ├── dns_scanner.py              # DNS record querying module
│   ├── subdomain_discovery.py     # Subdomain discovery (CT logs + wordlist)
│   └── wildcard_detector.py       # Wildcard DNS detection
├── export/
│   ├── __init__.py
│   └── excel_exporter.py          # Excel file generation
├── utils/
│   ├── __init__.py
│   └── validators.py              # Domain validation utilities
└── static/
    ├── index.html                 # Frontend HTML
    ├── style.css                  # Styling
    └── script.js                  # Client-side JavaScript
```

## 🛠️ Setup Guide

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone or navigate to the project directory**
   ```bash
   cd voiddns
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation**
   ```bash
   python -c "import dns.resolver; import openpyxl; import fastapi; print('All dependencies installed successfully!')"
   ```

## 🚀 Running the Application

### Start the Server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Access the Application

Open your web browser and navigate to:
```
http://localhost:8000
```

### API Documentation

FastAPI provides automatic API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📖 User Guide

### Basic Usage

1. **Enter Domain**: Type a domain name (e.g., `example.com`) in the input field
   - Do not include `http://` or `https://`
   - Top-level domain required (e.g., `.com`, `.org`)

2. **Configure Options**:
   - **Enable Subdomain Discovery**: Check to discover subdomains (recommended)
   - **Custom DNS Resolver**: Optionally specify a different DNS server (default: 1.1.1.1)

3. **Scan**: Click "Scan and Download Excel" button

4. **Download**: Excel file automatically downloads when scan completes

### Excel Report Structure

The generated Excel file contains multiple sheets:

#### Summary Sheet
- Domain scanned
- Scan timestamp
- Total subdomains discovered
- Total DNS records found
- Record type breakdown with counts

#### Record Type Sheets
Each DNS record type gets its own sheet with:
- Subdomain
- Record name
- TTL (Time To Live)
- Type-specific fields (e.g., priority for MX, IP for A records)

#### Errors Sheet
Lists any errors encountered during scanning:
- Domain that failed
- Record type attempted
- Error type
- Error details

### Advanced Configuration

Edit `config.py` to customize:

```python
# DNS resolver
DNS_RESOLVER = "1.1.1.1"  # Change to your preferred DNS server

# Timeout settings
DNS_TIMEOUT = 5  # Increase for slower networks

# Subdomain discovery
SUBDOMAIN_WORDLIST = [...]  # Add custom subdomain words

# Performance
MAX_CONCURRENT_QUERIES = 50  # Adjust based on system resources
```

## 🔧 API Reference

### POST /scan

Scan a domain and return Excel file with results.

**Request Body:**
```json
{
  "domain": "example.com",
  "enable_subdomain_discovery": true,
  "custom_resolver": "8.8.8.8"
}
```

**Parameters:**
- `domain` (required): Domain name to scan
- `enable_subdomain_discovery` (optional): Enable subdomain discovery (default: true)
- `custom_resolver` (optional): Custom DNS resolver IP

**Response:**
- Excel file download (.xlsx format)

**Status Codes:**
- `200 OK`: Scan successful, returns Excel file
- `400 Bad Request`: Invalid domain format
- `500 Internal Server Error`: Scan failed

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "VoidDNS Scanner",
  "version": "1.0.0"
}
```

## 🎯 Use Cases

1. **Security Audits**: Discover all subdomains and DNS records for security assessment
2. **DNS Migration**: Document current DNS configuration before migration
3. **Infrastructure Mapping**: Map organization's DNS infrastructure
4. **Subdomain Takeover Prevention**: Identify unused subdomains
5. **DNS Inventory**: Maintain comprehensive DNS record inventory

## ⚙️ Troubleshooting

### Common Issues

**Issue**: DNS queries timing out
- **Solution**: Increase `DNS_TIMEOUT` in `config.py` or use a faster DNS resolver

**Issue**: Certificate Transparency API not responding
- **Solution**: Disable subdomain discovery or wait and retry (crt.sh can be slow)

**Issue**: Too many subdomains discovered (wildcard DNS)
- **Solution**: The application automatically detects and filters wildcard DNS

**Issue**: Port 8000 already in use
- **Solution**: Change port in `main.py` or kill process using port 8000

### Windows-Specific Notes

- Use `python` instead of `python3`
- Use backslashes `\` for paths
- Activate virtual environment: `venv\Scripts\activate`

### Linux/Mac-Specific Notes

- May need `python3` and `pip3` commands
- Activate virtual environment: `source venv/bin/activate`
- Ensure proper permissions for file operations

## 🔒 Security Considerations

- **Rate Limiting**: Consider implementing rate limiting for production deployments
- **Input Validation**: Domain validation prevents injection attacks
- **DNS Resolver**: Default uses Cloudflare's 1.1.1.1 (privacy-focused)
- **Error Handling**: Graceful error handling prevents information leakage

## 🚀 Production Deployment

For production deployment:

1. **Use a production ASGI server**:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
   ```

2. **Add reverse proxy** (nginx/Apache)

3. **Enable HTTPS** with SSL certificates

4. **Add authentication** if needed

5. **Configure firewall** rules

6. **Monitor logs** and performance

## 📝 License

This project is provided as-is for educational and professional use.

## 🤝 Contributing

Contributions welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

## 📧 Support

For issues or questions:
1. Check this README
2. Review the API documentation at `/docs`
3. Check error logs in the console

## 🔄 Version History

**v1.0.0** (Current)
- Initial release
- 19 DNS record types
- Subdomain discovery (CT logs + wordlist)
- Wildcard detection
- Excel export with multiple sheets
- Async/concurrent scanning
- Clean web interface

## 🙏 Acknowledgments

- **dnspython**: DNS query library
- **FastAPI**: Modern web framework
- **openpyxl**: Excel file generation
- **crt.sh**: Certificate Transparency log API
- **Cloudflare**: Default DNS resolver (1.1.1.1)

Designed and deployed as part of my homelab infrastructure, with AI-assisted code generation.
