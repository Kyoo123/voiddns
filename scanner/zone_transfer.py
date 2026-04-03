"""
Zone Transfer Module - Attempts AXFR zone transfer for comprehensive record discovery
"""
import dns.zone
import dns.query
import dns.resolver
from typing import Set, List
import config


class ZoneTransfer:
    """Attempts DNS zone transfer (AXFR) to discover all records"""

    def __init__(self):
        """Initialize Zone Transfer scanner"""
        self.resolver = dns.resolver.Resolver()
        self.resolver.nameservers = [config.DNS_RESOLVER]
        self.resolver.timeout = config.DNS_TIMEOUT

    def get_nameservers(self, domain: str) -> List[str]:
        """
        Get nameserver hostnames for a domain

        Args:
            domain: Domain to find nameservers for

        Returns:
            List of nameserver hostnames
        """
        ns_list = []
        try:
            ns_records = self.resolver.resolve(domain, 'NS')
            for ns in ns_records:
                ns_list.append(ns.target.to_text().rstrip('.'))
        except:
            pass
        return ns_list

    def attempt_zone_transfer(self, domain: str, nameserver: str) -> Set[str]:
        """
        Attempt zone transfer from a specific nameserver

        Args:
            domain: Domain to transfer
            nameserver: Nameserver hostname to query

        Returns:
            Set of discovered subdomains (empty if transfer fails)
        """
        subdomains = set()

        try:
            # Resolve nameserver to IP
            ns_ip = None
            try:
                answers = self.resolver.resolve(nameserver, 'A')
                ns_ip = str(answers[0])
            except:
                try:
                    answers = self.resolver.resolve(nameserver, 'AAAA')
                    ns_ip = str(answers[0])
                except:
                    return subdomains

            if not ns_ip:
                return subdomains

            # Attempt zone transfer
            zone = dns.zone.from_xfr(dns.query.xfr(ns_ip, domain, timeout=10))

            # Extract all names from zone
            for name, node in zone.nodes.items():
                subdomain = name.to_text()
                if subdomain == '@':
                    subdomains.add(domain)
                else:
                    full_name = f"{subdomain}.{domain}" if subdomain else domain
                    subdomains.add(full_name)

        except dns.exception.FormError:
            # Zone transfer refused (expected for most domains)
            pass
        except Exception:
            # Any other error (timeout, connection refused, etc.)
            pass

        return subdomains

    def discover_via_zone_transfer(self, domain: str) -> Set[str]:
        """
        Attempt zone transfer on all nameservers for a domain

        Args:
            domain: Domain to scan

        Returns:
            Set of discovered subdomains
        """
        all_subdomains = set()

        # Get nameservers
        nameservers = self.get_nameservers(domain)

        # Try zone transfer on each nameserver
        for ns in nameservers:
            subdomains = self.attempt_zone_transfer(domain, ns)
            all_subdomains.update(subdomains)

        return all_subdomains
