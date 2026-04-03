# VoidDNS Improvements - Enhanced Discovery

## What Was Changed

To improve subdomain and DNS record discovery (matching or exceeding tools like DNSdumpster), the following enhancements were made:

### 1. **Expanded Subdomain Wordlist** (config.py)
- Increased from ~100 to **250+ common subdomain names**
- Added categories:
  - Cloud services (aws, azure, gcp)
  - CI/CD (jenkins, gitlab, github)
  - Monitoring (grafana, kibana, prometheus)
  - Security (vpn, auth, sso)
  - Business apps (jira, confluence, crm)
  - Regional/language variants
  - Legacy/new/version variants

### 2. **Multiple DNS Resolvers** (dns_scanner.py)
- Now queries **multiple DNS resolvers** simultaneously:
  - Google DNS (8.8.8.8)
  - Cloudflare (1.1.1.1)
  - Your system's default resolver
- Different resolvers may have different cached/visible records
- Increased timeout from 5s to **10 seconds**

### 3. **Zone Transfer Support** (NEW: zone_transfer.py)
- Attempts AXFR zone transfer on all nameservers
- If misconfigured, can reveal ALL subdomains instantly
- Gracefully fails if refused (as expected)

### 4. **Authoritative Nameserver Queries** (dns_scanner.py)
- Added method to discover and cache authoritative nameservers
- Can query authoritative NS directly for more complete data

### 5. **Less Aggressive Wildcard Filtering** (main.py)
- Wildcard filtering now only applied if:
  - Wildcard is detected AND
  - More than 20 subdomains found
- Prevents over-filtering of legitimate records

### 6. **Better CT Log Parsing** (subdomain_discovery.py)
- Improved extraction from Certificate Transparency logs
- Better handling of wildcard certificates
- Extracts both common_name and name_value fields

## Why Records Might Still Be Missing

Even with these improvements, some tools like DNSdumpster may find more because they:

1. **Use larger wordlists** (10,000+ entries vs our 250+)
2. **Query historical DNS data** (passive DNS databases)
3. **Use multiple CT log sources** (not just crt.sh)
4. **Have access to proprietary data sources**
5. **Perform deeper recursive discovery**

## Further Improvements You Can Make

### Option 1: Add More Wordlist Entries
Edit `config.py` and add more entries to `SUBDOMAIN_WORDLIST`:
```python
SUBDOMAIN_WORDLIST = [
    # ... existing entries ...
    "your-custom-subdomain",
    "another-one",
    # Add as many as you want
]
```

### Option 2: Use External Wordlist File
Create a file `subdomains.txt` with one subdomain per line and modify `config.py`:
```python
# Load from file
with open('subdomains.txt', 'r') as f:
    SUBDOMAIN_WORDLIST = [line.strip() for line in f if line.strip()]
```

### Option 3: Increase Performance Settings
Edit `config.py`:
```python
MAX_CONCURRENT_QUERIES = 100  # Increase from 50 (if your system can handle it)
DNS_TIMEOUT = 15  # Increase timeout for slower networks
```

### Option 4: Try Different DNS Resolver
Some networks/resolvers may have better visibility:
```python
DNS_RESOLVER = "9.9.9.9"  # Quad9
DNS_RESOLVER = "208.67.222.222"  # OpenDNS
```

### Option 5: Add More CT Log Sources
Modify `scanner/subdomain_discovery.py` to query additional CT log APIs:
- Google CT logs
- Censys.io API (requires API key)
- SecurityTrails API (requires API key)

### Option 6: Enable Recursive Subdomain Discovery
If a subdomain `mail.example.com` is found, try common patterns:
- `smtp.mail.example.com`
- `imap.mail.example.com`
- etc.

## Testing the Improvements

To test if improvements work:

1. **Restart the server** (close and run `run.bat` or `run.sh` again)
2. **Scan a known domain** with many subdomains (e.g., `google.com`, `github.com`)
3. **Compare results** with previous scan
4. **Check the Excel file** - look at:
   - Summary sheet for total subdomain count
   - Individual record sheets for discovered records

## Performance Impact

These improvements will:
- ✅ Find more subdomains and records
- ⚠️ Take slightly longer to complete
- ⚠️ Use more bandwidth (more DNS queries)
- ⚠️ May trigger rate limiting on public DNS servers (rare)

## Troubleshooting

**If scans are too slow:**
- Reduce `MAX_CONCURRENT_QUERIES` in config.py
- Reduce wordlist size
- Decrease `DNS_TIMEOUT`

**If you get rate limited:**
- Use your own DNS server
- Reduce concurrent queries
- Add delays between queries

**If wildcard domains show too many false positives:**
- Increase the threshold in main.py:
  ```python
  if wildcard_detected and len(discovered_subdomains) > 50:  # Changed from 20
  ```

## Summary

Your VoidDNS scanner now has:
- ✅ 250+ subdomain wordlist (vs 100)
- ✅ Multiple DNS resolver support
- ✅ Zone transfer attempts
- ✅ Better timeout handling
- ✅ Smarter wildcard filtering
- ✅ Enhanced CT log parsing

This should significantly improve discovery rates compared to the original version!
