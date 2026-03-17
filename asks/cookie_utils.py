__all__ = ["CookieTracker", "parse_cookies"]


from .response_objects import Cookie


class CookieTracker:
    """
    Class for holding cookies in sessions, adding statefullness to
    the otherwise stateless general http method functions.
    """

    def __init__(self):
        """Initialize the CookieTracker with an empty cookie storage."""
        self._cookies = {}  # Dictionary to store cookies by domain

    def get_additional_cookies(self, netloc, path):
        """
        Get cookies that should be sent with a request to the given netloc and path.
        
        Args:
            netloc: The network location (domain) for the request
            path: The path for the request
            
        Returns:
            A list of Cookie objects that match the netloc and path
        """
        cookies_to_send = []
        if netloc in self._cookies:
            for cookie in self._cookies[netloc]:
                # Check if cookie path matches (default to '/' if not specified)
                cookie_path = getattr(cookie, 'path', '/')
                if path.startswith(cookie_path):
                    cookies_to_send.append(cookie)
        return cookies_to_send

    def _store_cookies(self, response_obj):
        """
        Store cookies from a response object.
        
        Args:
            response_obj: The response object containing cookies to store
        """
        if hasattr(response_obj, 'cookies') and response_obj.cookies:
            for cookie in response_obj.cookies:
                # Get the host from the cookie
                host = getattr(cookie, 'host', None)
                if host:
                    if host not in self._cookies:
                        self._cookies[host] = []
                    self._cookies[host].append(cookie)

    def _check_cookies(self, endpoint):
        """
        Check if there are any stored cookies for the given endpoint.
        
        Args:
            endpoint: The endpoint URL to check cookies for
            
        Returns:
            True if cookies exist for the endpoint, False otherwise
        """
        # Extract netloc from endpoint
        from urllib.parse import urlparse
        parsed = urlparse(endpoint)
        netloc = parsed.netloc
        
        return netloc in self._cookies and len(self._cookies[netloc]) > 0

    def _get_cookies_to_send(self, domain_list):
        """
        Get all cookies to send for a list of domains.
        
        Args:
            domain_list: A list of domains to get cookies for
            
        Returns:
            A list of Cookie objects for all the specified domains
        """
        cookies = []
        for domain in domain_list:
            if domain in self._cookies:
                cookies.extend(self._cookies[domain])
        return cookies


def parse_cookies(response, host):
    """
    Sticks cookies to a response.
    """
    cookie_pie = []
    try:
        for cookie in response.headers["set-cookie"]:
            cookie_jar = {}
            name_val, *rest = cookie.split(";")
            name, value = name_val.split("=", 1)
            cookie_jar["name"] = name.strip()
            cookie_jar["value"] = value
            for item in rest:
                try:
                    name, value = item.split("=")
                    if value.startswith("."):
                        value = value[1:]
                    cookie_jar[name.lower().lstrip()] = value
                except ValueError:
                    cookie_jar[item.lower().lstrip()] = True
            cookie_pie.append(cookie_jar)
        response.cookies = [Cookie(host, x) for x in cookie_pie]
    except KeyError:
        pass
