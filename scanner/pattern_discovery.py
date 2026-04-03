"""
Pattern-based Subdomain Discovery - Discovers numbered/patterned subdomains
"""
import dns.resolver
import asyncio
from typing import Set, List
from concurrent.futures import ThreadPoolExecutor
import re
import config


class PatternDiscovery:
    """Discovers subdomains based on detected patterns"""

    def __init__(self, resolver_ip: str = None):
        """
        Initialize Pattern Discovery

        Args:
            resolver_ip: Custom DNS resolver IP
        """
        self.resolver = dns.resolver.Resolver()
        self.resolver.nameservers = [resolver_ip or config.DNS_RESOLVER]
        self.resolver.timeout = config.DNS_TIMEOUT
        self.resolver.lifetime = config.DNS_TIMEOUT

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

    def extract_patterns(self, subdomains: Set[str]) -> List[dict]:
        """
        Extract patterns from discovered subdomains

        Args:
            subdomains: Set of known subdomains

        Returns:
            List of pattern dictionaries with base and range
        """
        patterns = []

        for subdomain in subdomains:
            # Remove domain suffix to get just the prefix
            parts = subdomain.split('.')
            if len(parts) < 2:
                continue

            prefix = parts[0]

            # Pattern 1: ends with number (e.g., "server1", "p3")
            match = re.match(r'^(.+?)(\d+)$', prefix)
            if match:
                base = match.group(1)
                num = int(match.group(2))
                patterns.append({
                    'base': base,
                    'current_num': num,
                    'suffix': '.'.join(parts[1:]),
                    'pattern_type': 'suffix_number'
                })

            # Pattern 2: number in middle with dash (e.g., "bpk-p3")
            match = re.match(r'^(.+?)-([a-z]+)(\d+)$', prefix)
            if match:
                prefix_part = match.group(1)
                letter_part = match.group(2)
                num = int(match.group(3))
                patterns.append({
                    'base': f"{prefix_part}-{letter_part}",
                    'current_num': num,
                    'suffix': '.'.join(parts[1:]),
                    'pattern_type': 'dash_letter_number'
                })

            # Pattern 3: just number with dash (e.g., "app-3")
            match = re.match(r'^(.+?)-(\d+)$', prefix)
            if match:
                base = match.group(1)
                num = int(match.group(2))
                patterns.append({
                    'base': f"{base}-",
                    'current_num': num,
                    'suffix': '.'.join(parts[1:]),
                    'pattern_type': 'dash_number'
                })

        return patterns

    def generate_pattern_variations(self, pattern: dict, range_size: int = 10) -> List[str]:
        """
        Generate subdomain variations based on pattern

        Args:
            pattern: Pattern dictionary
            range_size: How many variations to try

        Returns:
            List of subdomain variations to test
        """
        variations = []
        base = pattern['base']
        current_num = pattern['current_num']
        suffix = pattern['suffix']

        # Try numbers around the current one
        start = max(1, current_num - 5)
        end = current_num + range_size

        for i in range(start, end + 1):
            if pattern['pattern_type'] == 'dash_number':
                subdomain = f"{base}{i}.{suffix}"
            else:
                subdomain = f"{base}{i}.{suffix}"
            variations.append(subdomain)

        return variations

    async def discover_from_patterns_async(self, known_subdomains: Set[str]) -> Set[str]:
        """
        Discover new subdomains based on patterns in known subdomains

        Args:
            known_subdomains: Set of already discovered subdomains

        Returns:
            Set of newly discovered subdomains
        """
        new_subdomains = set()

        # Extract patterns
        patterns = self.extract_patterns(known_subdomains)

        if not patterns:
            return new_subdomains

        # Generate all variations to test
        all_variations = []
        for pattern in patterns:
            variations = self.generate_pattern_variations(
                pattern,
                range_size=config.PATTERN_RANGE if hasattr(config, 'PATTERN_RANGE') else 10
            )
            all_variations.extend(variations)

        # Remove duplicates and already known subdomains
        all_variations = list(set(all_variations) - known_subdomains)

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

    def discover_from_patterns(self, known_subdomains: Set[str]) -> Set[str]:
        """
        Synchronous wrapper for discover_from_patterns_async

        Args:
            known_subdomains: Set of already discovered subdomains

        Returns:
            Set of newly discovered subdomains
        """
        return asyncio.run(self.discover_from_patterns_async(known_subdomains))
