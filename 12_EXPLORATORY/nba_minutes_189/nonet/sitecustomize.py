"""W189.4: every replay here runs with no network. The NBA board path fetches the league's injury report when no copy is cached;
this block may not pull from a league's site, so a lookup fails and the run sees "no report", which InjurySnapshots already handles."""
import socket


def _refused(*a, **k):
    raise OSError("network off for this replay (W189.4)")


socket.getaddrinfo = _refused
socket.socket.connect = _refused
