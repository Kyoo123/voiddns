"""
VoidDNS - DNS Scanner Web Application
Main FastAPI application
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, validator
from typing import Optional
import asyncio
from datetime import datetime
import io

# Import modules
from scanner.dns_scanner import DNSScanner
from scanner.subdomain_discovery import SubdomainDiscovery
from scanner.wildcard_detector import WildcardDetector
from scanner.zone_transfer import ZoneTransfer
from scanner.pattern_discovery import PatternDiscovery
from scanner.multilevel_discovery import MultiLevelDiscovery
from export.excel_exporter import ExcelExporter
from utils.validators import validate_domain, normalize_domain
import config


# FastAPI app
app = FastAPI(
    title="VoidDNS Scanner",
    description="DNS record scanner with subdomain discovery and Excel export",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request models
class ScanRequest(BaseModel):
    """Request model for DNS scan"""
    domain: str
    enable_subdomain_discovery: bool = True
    custom_resolver: Optional[str] = None

    @validator('domain')
    def validate_domain_format(cls, v):
        """Validate domain format"""
        is_valid, error_msg = validate_domain(v)
        if not is_valid:
            raise ValueError(error_msg)
        return normalize_domain(v)


# Response models
class ScanProgress(BaseModel):
    """Progress update model"""
    stage: str
    message: str
    progress: int


async def perform_full_scan(domain: str, enable_subdomain_discovery: bool = True,
                           custom_resolver: Optional[str] = None) -> dict:
    """
    Perform complete DNS scan including subdomain discovery

    Args:
        domain: Domain to scan
        enable_subdomain_discovery: Enable subdomain discovery
        custom_resolver: Custom DNS resolver IP

    Returns:
        Complete scan results dictionary
    """
    results = {
        "domain": domain,
        "timestamp": datetime.now().isoformat(),
        "subdomains_discovered": [],
        "total_subdomains": 0,
        "results": [],
        "wildcard_detected": False
    }

    # Initialize scanners
    dns_scanner = DNSScanner(custom_resolver)
    subdomain_discovery = SubdomainDiscovery(custom_resolver)
    wildcard_detector = WildcardDetector(custom_resolver)
    zone_transfer = ZoneTransfer()
    pattern_discovery = PatternDiscovery(custom_resolver)
    multilevel_discovery = MultiLevelDiscovery(custom_resolver)

    # Step 1: Detect wildcard DNS
    wildcard_detected = await wildcard_detector.detect_wildcard_async(domain)
    results["wildcard_detected"] = wildcard_detected

    # Step 2: Discover subdomains
    if enable_subdomain_discovery:
        print(f"[*] Starting subdomain discovery for {domain}")

        # 2a. CT Logs + Wordlist (Primary discovery)
        discovered_subdomains = await subdomain_discovery.discover_subdomains(domain)
        print(f"[+] Found {len(discovered_subdomains)} subdomains from CT logs and wordlist")

        # 2b. Zone transfer
        loop = asyncio.get_event_loop()
        zone_subdomains = await loop.run_in_executor(
            None, zone_transfer.discover_via_zone_transfer, domain
        )
        if zone_subdomains:
            print(f"[+] Zone transfer found {len(zone_subdomains)} subdomains")
        discovered_subdomains.update(zone_subdomains)

        # 2c. Pattern-based discovery
        if hasattr(config, 'ENABLE_PATTERN_GENERATION') and config.ENABLE_PATTERN_GENERATION:
            pattern_subdomains = await pattern_discovery.discover_from_patterns_async(discovered_subdomains)
            if pattern_subdomains:
                print(f"[+] Pattern discovery found {len(pattern_subdomains)} additional subdomains")
            discovered_subdomains.update(pattern_subdomains)

        # 2d. Multi-level subdomain discovery (api.prod.domain.com, etc.)
        if hasattr(config, 'ENABLE_MULTILEVEL_DISCOVERY') and config.ENABLE_MULTILEVEL_DISCOVERY:
            multilevel_subdomains = await multilevel_discovery.discover_multilevel_async(discovered_subdomains)
            if multilevel_subdomains:
                print(f"[+] Multi-level discovery found {len(multilevel_subdomains)} nested subdomains")
            discovered_subdomains.update(multilevel_subdomains)

        # 2e. Wildcard filtering
        if wildcard_detected and len(discovered_subdomains) > 20:
            before_filter = len(discovered_subdomains)
            discovered_subdomains = wildcard_detector.filter_wildcard_subdomains(discovered_subdomains)
            print(f"[!] Wildcard filtering removed {before_filter - len(discovered_subdomains)} false positives")

        print(f"[✓] Total subdomains discovered: {len(discovered_subdomains)}")
    else:
        discovered_subdomains = {domain}

    results["subdomains_discovered"] = sorted(list(discovered_subdomains))
    results["total_subdomains"] = len(discovered_subdomains)

    # Step 3: Scan each subdomain for DNS records
    scan_tasks = []
    for subdomain in discovered_subdomains:
        scan_tasks.append(dns_scanner.scan_domain_async(subdomain))

    # Execute all scans concurrently
    scan_results = await asyncio.gather(*scan_tasks)
    results["results"] = scan_results

    return results


@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML page"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>VoidDNS Scanner</h1><p>Frontend not found. Please ensure static/index.html exists.</p>")


@app.post("/scan")
async def scan_domain(request: ScanRequest):
    """
    Scan a domain and return Excel file with results

    Args:
        request: Scan request containing domain and options

    Returns:
        Excel file as download
    """
    try:
        # Perform the scan
        scan_results = await perform_full_scan(
            domain=request.domain,
            enable_subdomain_discovery=request.enable_subdomain_discovery,
            custom_resolver=request.custom_resolver
        )

        # Generate Excel file
        exporter = ExcelExporter()
        excel_data = exporter.export_scan_results(scan_results, request.domain)

        # Generate filename
        filename = ExcelExporter.generate_filename(request.domain)

        # Return as streaming response
        return StreamingResponse(
            io.BytesIO(excel_data),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "VoidDNS Scanner",
        "version": "1.0.0"
    }


# Serve static files (CSS, JS, images)
try:
    app.mount("/static", StaticFiles(directory="static"), name="static")
except:
    pass  # Static directory might not exist yet


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
