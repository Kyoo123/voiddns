"""
Subdomain Discovery Module - Discovers subdomains using CT logs and wordlist
"""
import httpx
import asyncio
import dns.resolver
from typing import Set, List, Dict, Any
from concurrent.futures import ThreadPoolExecutor
import config
import json


class SubdomainDiscovery:
    """Subdomain discovery using Certificate Transparency logs and wordlist brute force"""

    def __init__(self, resolver_ip: str = None):
        """
        Initialize Subdomain Discovery

        Args:
            resolver_ip: Custom DNS resolver IP (default: config.DNS_RESOLVER)
        """
        self.resolver = dns.resolver.Resolver()
        self.resolver.nameservers = [resolver_ip or config.DNS_RESOLVER]
        self.resolver.timeout = config.DNS_TIMEOUT
        self.resolver.lifetime = config.DNS_TIMEOUT
        self.wordlist = self._load_wordlist()

    def _load_wordlist(self) -> List[str]:
        """Load wordlist from file or config"""
        if hasattr(config, 'USE_EXTERNAL_WORDLIST') and config.USE_EXTERNAL_WORDLIST:
            try:
                import os
                wordlist_path = config.EXTERNAL_WORDLIST_PATH
                if os.path.exists(wordlist_path):
                    with open(wordlist_path, 'r', encoding='utf-8') as f:
                        wordlist = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                    print(f"[+] Loaded {len(wordlist)} subdomains from {wordlist_path}")
                    return wordlist
            except Exception as e:
                print(f"[!] Failed to load external wordlist: {e}")

        return config.SUBDOMAIN_WORDLIST

    async def discover_from_ct_logs(self, domain: str) -> Set[str]:
        """
        Discover subdomains from Certificate Transparency logs via crt.sh

        Args:
            domain: Base domain to search

        Returns:
            Set of discovered subdomains
        """
        subdomains = set()

        try:
            url = config.CT_LOG_API.format(domain=domain)

            async with httpx.AsyncClient(timeout=config.CT_LOG_TIMEOUT, follow_redirects=True) as client:
                response = await client.get(url)

                if response.status_code == 200:
                    try:
                        # Parse JSON response from crt.sh
                        certificates = response.json()

                        for cert in certificates:
                            # Extract common name
                            if "common_name" in cert and cert["common_name"]:
                                cn = cert["common_name"].lower().strip()
                                if cn.endswith(domain) and cn != domain:
                                    # Remove wildcard asterisks
                                    cn = cn.replace("*.", "")
                                    if cn and cn != domain:
                                        subdomains.add(cn)

                            # Extract from name_value field (includes SANs)
                            if "name_value" in cert and cert["name_value"]:
                                names = cert["name_value"].split("\n")
                                for name in names:
                                    name = name.lower().strip()
                                    if name.endswith(domain) and name != domain:
                                        # Remove wildcard asterisks
                                        name = name.replace("*.", "")
                                        if name and name != domain:
                                            subdomains.add(name)

                    except json.JSONDecodeError:
                        pass  # Failed to parse JSON, return what we have

        except httpx.TimeoutException:
            pass  # Timeout occurred, return what we have
        except Exception:
            pass  # Any other error, return what we have

        return subdomains

    def check_subdomain_exists(self, subdomain: str) -> bool:
        """
        Check if a subdomain exists by performing a DNS query

        Args:
            subdomain: Subdomain to check

        Returns:
            True if subdomain exists, False otherwise
        """
        try:
            # Try A record first
            self.resolver.resolve(subdomain, "A")
            return True
        except dns.resolver.NXDOMAIN:
            return False
        except dns.resolver.NoAnswer:
            # No A record, but domain exists - try AAAA
            try:
                self.resolver.resolve(subdomain, "AAAA")
                return True
            except:
                # Try any other record to confirm existence
                try:
                    self.resolver.resolve(subdomain, "MX")
                    return True
                except:
                    return False
        except:
            return False

    async def discover_from_wordlist(self, domain: str, wordlist: List[str] = None) -> Set[str]:
        """
        Discover subdomains using wordlist brute force

        Args:
            domain: Base domain to test
            wordlist: Custom wordlist (default: self.wordlist)

        Returns:
            Set of discovered subdomains
        """
        if wordlist is None:
            wordlist = self.wordlist

        subdomains = set()

        # Generate list of subdomains to test
        test_domains = [f"{word}.{domain}" for word in wordlist]

        # Use ThreadPoolExecutor for DNS queries
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=config.MAX_CONCURRENT_QUERIES) as executor:
            tasks = [
                loop.run_in_executor(executor, self.check_subdomain_exists, test_domain)
                for test_domain in test_domains
            ]
            results = await asyncio.gather(*tasks)

        # Collect successful subdomains
        for test_domain, exists in zip(test_domains, results):
            if exists:
                subdomains.add(test_domain)

        return subdomains

    async def discover_subdomains(self, domain: str, enable_ct_logs: bool = True, enable_wordlist: bool = True) -> Set[str]:
        """
        Discover all subdomains using multiple methods

        Args:
            domain: Base domain to discover subdomains for
            enable_ct_logs: Enable CT log discovery
            enable_wordlist: Enable wordlist brute force

        Returns:
            Set of all discovered unique subdomains
        """
        all_subdomains = set()

        # Add the base domain itself
        all_subdomains.add(domain)

        tasks = []

        # CT Logs discovery
        if enable_ct_logs:
            tasks.append(self.discover_from_ct_logs(domain))

        # Wordlist brute force
        if enable_wordlist:
            tasks.append(self.discover_from_wordlist(domain))

        # Run all discovery methods concurrently
        if tasks:
            results = await asyncio.gather(*tasks)
            for result_set in results:
                all_subdomains.update(result_set)

        return all_subdomains

    def discover_subdomains_sync(self, domain: str, enable_ct_logs: bool = True, enable_wordlist: bool = True) -> Set[str]:
        """
        Synchronous wrapper for discover_subdomains

        Args:
            domain: Base domain to discover subdomains for
            enable_ct_logs: Enable CT log discovery
            enable_wordlist: Enable wordlist brute force

        Returns:
            Set of all discovered unique subdomains
        """
        return asyncio.run(self.discover_subdomains(domain, enable_ct_logs, enable_wordlist))
