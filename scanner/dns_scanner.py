"""
DNS Scanner Module - Performs DNS queries for various record types
"""
import dns.resolver
import dns.exception
import asyncio
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor
import config


class DNSScanner:
    """DNS Scanner for querying various DNS record types"""

    def __init__(self, resolver_ip: str = None):
        """
        Initialize DNS Scanner

        Args:
            resolver_ip: Custom DNS resolver IP (default: config.DNS_RESOLVER)
        """
        self.resolver = dns.resolver.Resolver()

        # Use multiple resolvers for better coverage
        if resolver_ip:
            self.resolver.nameservers = [resolver_ip]
        elif hasattr(config, 'USE_SYSTEM_RESOLVER') and config.USE_SYSTEM_RESOLVER:
            # Use system resolver plus public ones
            self.resolver.nameservers = [
                config.DNS_RESOLVER,  # Google or specified
                "1.1.1.1",           # Cloudflare
                "8.8.8.8",           # Google backup
            ]
        else:
            self.resolver.nameservers = [config.DNS_RESOLVER]

        self.resolver.timeout = config.DNS_TIMEOUT
        self.resolver.lifetime = config.DNS_TIMEOUT
        self.authoritative_ns = {}  # Cache for authoritative nameservers

    def get_authoritative_nameservers(self, domain: str) -> List[str]:
        """
        Get authoritative nameservers for a domain

        Args:
            domain: Domain to find nameservers for

        Returns:
            List of nameserver IP addresses
        """
        if domain in self.authoritative_ns:
            return self.authoritative_ns[domain]

        ns_ips = []
        try:
            # Get NS records
            ns_records = self.resolver.resolve(domain, 'NS')
            for ns in ns_records:
                ns_name = ns.target.to_text()
                try:
                    # Resolve NS to IP
                    ns_ip_records = self.resolver.resolve(ns_name, 'A')
                    for ip in ns_ip_records:
                        ns_ips.append(ip.address)
                except:
                    pass
        except:
            pass

        self.authoritative_ns[domain] = ns_ips
        return ns_ips

    def query_record(self, domain: str, record_type: str) -> Dict[str, Any]:
        """
        Query a specific DNS record type for a domain

        Args:
            domain: Domain name to query
            record_type: DNS record type (A, AAAA, MX, etc.)

        Returns:
            Dictionary containing query results or error information
        """
        try:
            answers = self.resolver.resolve(domain, record_type)
            records = []

            for rdata in answers:
                record_data = {
                    "subdomain": domain,
                    "name": answers.name.to_text(),
                    "ttl": answers.rrset.ttl,
                    "type": record_type,
                }

                # Parse different record types
                if record_type == "A" or record_type == "AAAA":
                    record_data["value"] = rdata.address

                elif record_type == "MX":
                    record_data["priority"] = rdata.preference
                    record_data["value"] = rdata.exchange.to_text()

                elif record_type == "NS":
                    record_data["value"] = rdata.target.to_text()

                elif record_type == "TXT" or record_type == "SPF":
                    # Combine all text strings
                    record_data["value"] = " ".join([s.decode() if isinstance(s, bytes) else s for s in rdata.strings])

                elif record_type == "SOA":
                    record_data["mname"] = rdata.mname.to_text()
                    record_data["rname"] = rdata.rname.to_text()
                    record_data["serial"] = rdata.serial
                    record_data["refresh"] = rdata.refresh
                    record_data["retry"] = rdata.retry
                    record_data["expire"] = rdata.expire
                    record_data["minimum"] = rdata.minimum
                    record_data["value"] = f"{rdata.mname.to_text()} {rdata.rname.to_text()}"

                elif record_type == "CNAME":
                    record_data["value"] = rdata.target.to_text()

                elif record_type == "SRV":
                    record_data["priority"] = rdata.priority
                    record_data["weight"] = rdata.weight
                    record_data["port"] = rdata.port
                    record_data["target"] = rdata.target.to_text()
                    record_data["value"] = f"{rdata.priority} {rdata.weight} {rdata.port} {rdata.target.to_text()}"

                elif record_type == "CAA":
                    record_data["flags"] = rdata.flags
                    record_data["tag"] = rdata.tag.decode() if isinstance(rdata.tag, bytes) else rdata.tag
                    record_data["value"] = rdata.value.decode() if isinstance(rdata.value, bytes) else rdata.value

                elif record_type == "NAPTR":
                    record_data["order"] = rdata.order
                    record_data["preference"] = rdata.preference
                    record_data["flags"] = rdata.flags.decode() if isinstance(rdata.flags, bytes) else rdata.flags
                    record_data["service"] = rdata.service.decode() if isinstance(rdata.service, bytes) else rdata.service
                    record_data["regexp"] = rdata.regexp.decode() if isinstance(rdata.regexp, bytes) else rdata.regexp
                    record_data["replacement"] = rdata.replacement.to_text()
                    record_data["value"] = f"{rdata.order} {rdata.preference}"

                elif record_type == "DS":
                    record_data["key_tag"] = rdata.key_tag
                    record_data["algorithm"] = rdata.algorithm
                    record_data["digest_type"] = rdata.digest_type
                    record_data["digest"] = rdata.digest.hex()
                    record_data["value"] = f"{rdata.key_tag} {rdata.algorithm} {rdata.digest_type}"

                elif record_type == "DNSKEY":
                    record_data["flags"] = rdata.flags
                    record_data["protocol"] = rdata.protocol
                    record_data["algorithm"] = rdata.algorithm
                    record_data["value"] = f"Flags:{rdata.flags} Protocol:{rdata.protocol} Algorithm:{rdata.algorithm}"

                elif record_type == "SSHFP":
                    record_data["algorithm"] = rdata.algorithm
                    record_data["fp_type"] = rdata.fp_type
                    record_data["fingerprint"] = rdata.fingerprint.hex()
                    record_data["value"] = f"{rdata.algorithm} {rdata.fp_type}"

                else:
                    # Generic handling for other record types
                    record_data["value"] = str(rdata)

                records.append(record_data)

            return {
                "success": True,
                "domain": domain,
                "type": record_type,
                "records": records,
                "count": len(records)
            }

        except dns.resolver.NXDOMAIN:
            return {
                "success": False,
                "domain": domain,
                "type": record_type,
                "error": "NXDOMAIN",
                "error_detail": "Domain does not exist"
            }
        except dns.resolver.NoAnswer:
            return {
                "success": False,
                "domain": domain,
                "type": record_type,
                "error": "NoAnswer",
                "error_detail": f"No {record_type} records found"
            }
        except dns.resolver.Timeout:
            return {
                "success": False,
                "domain": domain,
                "type": record_type,
                "error": "Timeout",
                "error_detail": "DNS query timed out"
            }
        except dns.exception.DNSException as e:
            return {
                "success": False,
                "domain": domain,
                "type": record_type,
                "error": "DNSException",
                "error_detail": str(e)
            }
        except Exception as e:
            return {
                "success": False,
                "domain": domain,
                "type": record_type,
                "error": "UnknownError",
                "error_detail": str(e)
            }

    async def scan_domain_async(self, domain: str, record_types: List[str] = None) -> Dict[str, Any]:
        """
        Scan a domain for all record types asynchronously

        Args:
            domain: Domain name to scan
            record_types: List of record types to query (default: all types in config)

        Returns:
            Dictionary containing all query results
        """
        if record_types is None:
            record_types = config.DNS_RECORD_TYPES

        # Use ThreadPoolExecutor for CPU-bound DNS queries
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=config.MAX_CONCURRENT_QUERIES) as executor:
            tasks = [
                loop.run_in_executor(executor, self.query_record, domain, record_type)
                for record_type in record_types
            ]
            results = await asyncio.gather(*tasks)

        # Organize results by record type
        organized_results = {
            "domain": domain,
            "records": {},
            "errors": []
        }

        for result in results:
            if result["success"]:
                record_type = result["type"]
                organized_results["records"][record_type] = result["records"]
            else:
                # Only add to errors if it's not just "NoAnswer" (which is common)
                if result["error"] != "NoAnswer":
                    organized_results["errors"].append({
                        "domain": result["domain"],
                        "type": result["type"],
                        "error": result["error"],
                        "detail": result["error_detail"]
                    })

        return organized_results

    def scan_domain(self, domain: str, record_types: List[str] = None) -> Dict[str, Any]:
        """
        Synchronous wrapper for scan_domain_async

        Args:
            domain: Domain name to scan
            record_types: List of record types to query

        Returns:
            Dictionary containing all query results
        """
        return asyncio.run(self.scan_domain_async(domain, record_types))
