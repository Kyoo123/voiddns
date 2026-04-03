"""
Configuration file for VoidDNS scanner
"""

# DNS Configuration
DNS_RESOLVER = "8.8.8.8"  # Default DNS resolver (Google - more comprehensive)
DNS_TIMEOUT = 10  # Timeout in seconds for DNS queries
USE_SYSTEM_RESOLVER = True  # Also query system's default DNS resolver

# Record types to query
DNS_RECORD_TYPES = [
    "A", "AAAA", "MX", "NS", "TXT", "CAA", "SOA",
    "CNAME", "SRV", "DS", "DNSKEY", "NAPTR", "TLSA",
    "LOC", "SSHFP", "SPF", "CERT", "HINFO", "RP"
]

# Subdomain Discovery Configuration
ENABLE_SUBDOMAIN_DISCOVERY = True
CT_LOG_API = "https://crt.sh/?q=%25.{domain}&output=json"

# Wordlist source - use external file for massive lists
USE_EXTERNAL_WORDLIST = True
EXTERNAL_WORDLIST_PATH = "wordlists/subdomains-10000.txt"

SUBDOMAIN_WORDLIST = [
    # Common services
    "www", "mail", "ftp", "webmail", "smtp", "pop", "imap", "pop3", "email",
    "mx", "mx1", "mx2", "mx3", "exchange", "owa", "webdisk",

    # Name servers
    "ns", "ns1", "ns2", "ns3", "ns4", "ns5", "dns", "dns1", "dns2",

    # Control panels & admin
    "admin", "administrator", "cpanel", "whm", "control", "panel", "manage",

    # Web/App servers
    "www1", "www2", "www3", "web", "web1", "web2", "app", "apps", "api",
    "mobile", "m", "wap",

    # Development/Testing
    "dev", "development", "test", "testing", "stage", "staging", "demo",
    "beta", "alpha", "qa", "uat", "preview", "sandbox",

    # Content/Media
    "blog", "forum", "forums", "wiki", "shop", "store", "portal", "news",
    "media", "video", "images", "img", "static", "cdn", "assets", "files",
    "download", "downloads", "upload", "uploads",

    # Networking/Infrastructure
    "vpn", "proxy", "gateway", "firewall", "router", "remote", "ssh",
    "ftp", "sftp", "relay", "backup", "mirror",

    # Databases
    "db", "database", "mysql", "sql", "postgres", "mongo", "redis",

    # Monitoring/Stats
    "stats", "status", "monitor", "monitoring", "metrics", "analytics",
    "logs", "grafana", "kibana",

    # Security
    "secure", "ssl", "tls", "vpn", "auth", "sso", "oauth", "login",

    # Cloud/Hosting
    "cloud", "host", "server", "server1", "server2", "node", "node1",

    # Communication
    "chat", "sip", "voip", "meet", "zoom", "webrtc", "conference",

    # Business apps
    "crm", "cms", "erp", "hr", "support", "help", "helpdesk", "ticket",
    "jira", "confluence", "gitlab", "github", "git",

    # Autodiscovery
    "autodiscover", "autoconfig", "lyncdiscover", "_domainkey", "selector1", "selector2",

    # Regional/Language
    "en", "us", "uk", "de", "fr", "es", "jp", "cn", "www-en", "www-de",

    # Old/Legacy/New
    "old", "legacy", "archive", "new", "v2", "v3",

    # Directories
    "directory", "ldap", "ad", "activedirectory",

    # Office/Productivity
    "office", "office365", "sharepoint", "teams", "onedrive",

    # Marketing
    "marketing", "newsletter", "campaigns", "promo", "offers",

    # Mobile
    "android", "ios", "mobile-api",

    # Services
    "api-gateway", "ws", "websocket", "rest", "graphql",
    "search", "elasticsearch", "solr",

    # Containers/K8s
    "docker", "kubernetes", "k8s", "rancher", "registry",

    # CI/CD
    "jenkins", "ci", "cd", "build", "deploy",

    # Additional common
    "home", "start", "index", "main", "default", "localhost",
    "intranet", "internal", "private", "public", "external",
    "services", "service", "api-v1", "api-v2", "v1", "v2",
    "prod", "production", "preprod", "live",
    "calendar", "events", "booking", "reservation",
    "shop", "checkout", "cart", "payment", "pay",
    "docs", "documentation", "kb", "knowledgebase",
    "lists", "list", "directory",
    "cpanel", "plesk", "webmin",
    "svn", "cvs", "hg", "bitbucket",
    "mail2", "smtp2", "imap2",
    "ipv4", "ipv6", "ip",
    "t", "m1", "m2", "s1", "s2", "p1", "p2", "p3", "p4", "p5",
    "lb", "loadbalancer", "balancer",
    "cache", "memcache", "memcached", "varnish",

    # Additional patterns for Austrian/European domains
    "bpk", "bpk-p1", "bpk-p2", "bpk-p3", "bpk-test", "bpk-prod",
    "app1", "app2", "app3", "app4", "app5",
    "web1", "web2", "web3", "web4", "web5",
    "srv1", "srv2", "srv3", "srv4", "srv5",
    "node1", "node2", "node3", "node4", "node5",
    "host1", "host2", "host3", "host4", "host5",
    "server1", "server2", "server3", "server4", "server5",
    "prod1", "prod2", "prod3",
    "dev1", "dev2", "dev3",
    "test1", "test2", "test3",
    "stage1", "stage2", "stage3",
    "api1", "api2", "api3",
    "db1", "db2", "db3",
    "cache1", "cache2", "cache3"
]

# Enable automated pattern generation for numbered subdomains
ENABLE_PATTERN_GENERATION = True
# Generate patterns like: p1-p10, server1-server10, etc.
PATTERN_RANGE = 10  # How many numbers to try (1-10)

# Enable multi-level subdomain discovery (api.prod.domain.com, etc.)
ENABLE_MULTILEVEL_DISCOVERY = True

# Wildcard Detection
WILDCARD_TEST_SUBDOMAINS = [
    "nonexistent-random-subdomain-12345",
    "void-test-wildcard-99999",
    "invalid-subdomain-xyz-test"
]

# Performance
MAX_CONCURRENT_QUERIES = 50  # Maximum concurrent DNS queries
CT_LOG_TIMEOUT = 15  # Timeout for CT log API requests

# Excel Export
EXCEL_FILENAME_TEMPLATE = "{domain}_dns_report_{timestamp}.xlsx"
