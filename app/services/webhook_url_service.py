"""Webhook URL service with SSRF protection."""

import re
from urllib.parse import urlparse


class WebhookURLService:
    """Service for validating webhook destinations against SSRF."""
    
    # Blocked URL patterns
    BLOCKED_SCHEMES = ["file://", "ftp://", "smb://", "smbss://"]
    BLOCKED_HOSTS = [
        "localhost",
        "127.0.0.1", 
        "0.0.0.0",
        "::1",
        "link-local",
        "multicast",
    ]
    
    # Allowlisted schemes (only HTTPS in production)
    ALLOWED_SCHEMES = ["https:"]
    
    def validate_url(self, url: str) -> bool:
        """Validate URL against SSRF restrictions.
        
        Returns True if URL is allowed, False if blocked.
        """
        parsed = urlparse(url)
        
        # Check scheme
        if parsed.scheme not in self.ALLOWED_SCHEMES:
            return False
        
        # Check for blocked hosts
        hostname = parsed.hostname or ""
        hostname_lower = hostname.lower()
        
        # Block loopback and reserved addresses
        if hostname_lower in self.BLOCKED_HOSTS:
            return False
        
        # Block private IP ranges (10.x, 172.16-31.x, 192.168.x)
        if self._is_private_ip(hostname_lower):
            return False
        
        # Block link-local (169.254.x, fe80::)
        if self._is_link_local(hostname_lower):
            return False
        
        # Block multicast (224.0.0.0-239.255.255.255, ff00::)
        if self._is_multicast(hostname_lower):
            return False
        
        # Check for unsafe redirects
        if self._has_unsafe_redirect(url):
            return False
        
        return True
    
    def _is_private_ip(self, hostname: str) -> bool:
        """Check if hostname is a private IP address."""
        # 10.x.x.x
        if hostname.startswith("10."):
            return True
        # 172.16.x.x - 172.31.x.x
        if hostname.startswith("172."):
            parts = hostname.split(".")
            if len(parts) >= 2 and 16 <= int(parts[1]) <= 31:
                return True
        # 192.168.x.x
        if hostname.startswith("192.168."):
            return True
        # 169.254.x.x (link-local)
        if hostname.startswith("169.254."):
            return True
        return False
    
    def _is_link_local(self, hostname: str) -> bool:
        """Check if hostname is link-local."""
        # fe80::/10
        if hostname.startswith("fe80:"):
            return True
        # mDNS (.local)
        if hostname.endswith(".local"):
            return True
        return False
    
    def _is_multicast(self, hostname: str) -> bool:
        """Check if hostname is multicast."""
        # 224.0.0.0/4
        if hostname.startswith("224.") or hostname.startswith("239.") or hostname.startswith("232."):
            return True
        # ff00::/8
        if hostname.startswith("ff"):
            return True
        return False
    
    def _has_unsafe_redirect(self, url: str) -> bool:
        """Check for unsafe redirect patterns."""
        # Rejection of redirects to blocked destinations
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower()
        
        # Check redirect query parameters to blocked hosts
        if "redirect" in url.lower() or "url" in url.lower():
            # Could be redirect-based attack
            if any(host in url.lower() for host in self.BLOCKED_HOSTS):
                return True
        
        return False