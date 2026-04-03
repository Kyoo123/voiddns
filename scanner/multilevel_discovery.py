"""
Multi-Level Subdomain Discovery - Discovers nested subdomains like api.prod.domain.com
"""
import dns.resolver
import asyncio
from typing import Set, List
from concurrent.futures import ThreadPoolExecutor
import config


class MultiLevelDiscovery:
    """Discovers multi-level subdomains (nested subdomains)"""

    def __init__(self, resolver_ip: str = None):
        """
        Initialize Multi-Level Discovery

        Args:
            resolver_ip: Custom DNS resolver IP
        """
        self.resolver = dns.resolver.Resolver()
        self.resolver.nameservers = [resolver_ip or config.DNS_RESOLVER]
        self.resolver.timeout = config.DNS_TIMEOUT
        self.resolver.lifetime = config.DNS_TIMEOUT

        # Common second-level prefixes
        self.common_prefixes = [
            # Environments
            "prod", "production", "staging", "stage", "dev", "development",
            "test", "testing", "qa", "uat", "demo", "sandbox", "preview",

            # Regions
            "us", "eu", "asia", "apac", "emea", "uk", "de", "fr", "jp", "cn",
            "east", "west", "north", "south", "central",
            "us-east", "us-west", "eu-west", "eu-central",

            # Services
            "api", "www", "web", "app", "mobile", "admin", "internal", "external",
            "public", "private", "secure", "portal", "dashboard",

            # Infrastructure
            "cluster", "node", "server", "host", "vm", "container", "k8s",
            "lb", "proxy", "gateway", "edge", "cdn",
        ]

    def check_subdomain_exists(self, subdomain: str) -> bool:
        """
        Check if a subdomain exists

        Args:
            subdomain: Subdomain to check

        Returns:
            True if exists, False otherwise
        """
        try:
            self.resolver.resolve(subdomain, "A")
            return True
        except dns.resolver.NXDOMAIN:
            return False
        except dns.resolver.NoAnswer:
            try:
                self.resolver.resolve(subdomain, "AAAA")
                return True
            except:
                return False
        except:
            return False

    async def discover_multilevel_async(self, known_subdomains: Set[str]) -> Set[str]:
        """
        Discover multi-level subdomains from known single-level subdomains

        For example, if "prod.example.com" exists, try:
        - api.prod.example.com
        - www.prod.example.com
        - app.prod.example.com
        etc.

        Args:
            known_subdomains: Set of known first-level subdomains

        Returns:
            Set of discovered multi-level subdomains
        """
        new_subdomains = set()

        # Generate all combinations to test
        all_variations = []
        for subdomain in known_subdomains:
            for prefix in self.common_prefixes:
                variation = f"{prefix}.{subdomain}"
                all_variations.append(variation)

        # Remove duplicates
        all_variations = list(set(all_variations))

        # Test all variations concurrently
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=config.MAX_CONCURRENT_QUERIES) as executor:
            tasks = [
                loop.run_in_executor(executor, self.check_subdomain_exists, variation)
                for variation in all_variations
            ]
            results = await asyncio.gather(*tasks)

        # Collect successful variations
        for variation, exists in zip(all_variations, results):
            if exists:
                new_subdomains.add(variation)

        return new_subdomains

    def discover_multilevel(self, known_subdomains: Set[str]) -> Set[str]:
        """
        Synchronous wrapper for discover_multilevel_async

        Args:
            known_subdomains: Set of known first-level subdomains

        Returns:
            Set of discovered multi-level subdomains
        """
        return asyncio.run(self.discover_multilevel_async(known_subdomains))
