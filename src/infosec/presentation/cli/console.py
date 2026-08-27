from rich.console import Console


# Both streams are Consoles, and dishka resolves by type — hence two empty
# subclasses to tell them apart, same as UsernameRateLimiter / IPRateLimiter.


class OutConsole(Console): ...


class ErrConsole(Console): ...
