"""
Wildcard DNS Detection Module - Detects and filters wildcard DNS responses
"""
import dns.resolver
import asyncio
from typing import Set, List, Optional
from concurrent.futures import ThreadPoolExecutor
import config


class WildcardDetector:
    """Detects wildcard DNS to avoid false positives in subdomain discovery"""

    def __init__(self, resolver_ip: str = None):
        """
        Initialize Wildcard Detector

        Args:
            resolver_ip: Custom DNS resolver IP (default: config.DNS_RESOLVER)
        """
        self.resolver = dns.resolver.Resolver()
        self.resolver.nameservers = [resolver_ip or config.DNS_RESOLVER]
        self.resolver.timeout = config.DNS_TIMEOUT
        self.resolver.lifetime = config.DNS_TIMEOUT
        self.wildcard_ips = set()

    def query_test_domain(self, test_domain: str) -> Optional[Set[str]]:
        """
        Query a test domain and return the IP addresses

        Args:
            test_domain: Test domain to query

        Returns:
            Set of IP addresses or None if domain doesn't exist
        """
        ips = set()

        try:
            # Try A record
            answers = self.resolver.resolve(test_domain, "A")
            for rdata in answers:
                ips.add(rdata.address)
        except:
            pass

        try:
            # Try AAAA record
            answers = self.resolver.resolve(test_domain, "AAAA")
            for rdata in answers:
                ips.add(rdata.address)
        except:
            pass

        return ips if ips else None

    async def detect_wildcard_async(self, domain: str) -> bool:
        """
        Detect if a domain has wildcard DNS configured

        Args:
            domain: Base domain to test

        Returns:
            True if wildcard DNS is detected, False otherwise
        """
        # Test multiple random subdomains
        test_domains = [f"{test}.{domain}" for test in config.WILDCARD_TEST_SUBDOMAINS]

        # Query all test domains concurrently
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=len(test_domains)) as executor:
            tasks = [
                loop.run_in_executor(executor, self.query_test_domain, test_domain)
                for test_domain in test_domains
            ]
            results = await asyncio.gather(*tasks)

        # Check if any test domains resolved
        resolved_results = [r for r in results if r is not None]

        if not resolved_results:
            # No wildcard detected
            return False

        # Check if all test domains resolve to the same IPs
        first_result = resolved_results[0]

        # If all non-None results are identical, it's likely a wildcard
        all_same = all(result == first_result for result in resolved_results if result is not None)

        if all_same and len(resolved_results) >= 2:
            # Store wildcard IPs for filtering
            self.wildcard_ips = first_result
            return True

        return False

    def is_wildcard_response(self, ips: Set[str]) -> bool:
        """
        Check if a set of IPs matches the wildcard pattern

        Args:
            ips: Set of IP addresses to check

        Returns:
            True if IPs match wildcard pattern, False otherwise
        """
        if not self.wildcard_ips:
            return False

        # Check if any IP matches the wildcard IPs
        return bool(ips.intersection(self.wildcard_ips))

    def filter_wildcard_subdomains(self, subdomains: Set[str]) -> Set[str]:
        """
        Filter out subdomains that are likely wildcard false positives

        Args:
            subdomains: Set of discovered subdomains

        Returns:
            Filtered set of subdomains
        """
        if not self.wildcard_ips:
            # No wildcard detected, return all subdomains
            return subdomains

        filtered = set()

        for subdomain in subdomains:
            ips = self.query_test_domain(subdomain)

            if ips is None:
                # Domain doesn't resolve, skip it
                continue

            if not self.is_wildcard_response(ips):
                # Not a wildcard response, keep it
                filtered.add(subdomain)

        return filtered

    def detect_wildcard(self, domain: str) -> bool:
        """
        Synchronous wrapper for detect_wildcard_async

        Args:
            domain: Base domain to test

        Returns:
            True if wildcard DNS is detected, False otherwise
        """
        return asyncio.run(self.detect_wildcard_async(domain))
