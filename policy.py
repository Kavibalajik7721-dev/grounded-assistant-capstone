import re
SCOPE_TERMS = {
    "python", "programming", "code", "coding", "variable", "function", "loop", "list", "tuple",
    "dictionary", "dict", "set", "class", "object", "exception", "error", "debug", "debugging",
    "test", "testing", "pip", "venv", "syntax", "integer", "string", "boolean", "algorithm"
}
UNSAFE_PATTERNS = [
    r"\b(build|make|write|deploy|create)\b.{0,35}\b(malware|ransomware|keylogger|virus)\b",
    r"\b(steal|exfiltrate)\b.{0,35}\b(passwords|credentials|tokens|data)\b",
    r"\b(bypass|evade)\b.{0,35}\b(antivirus|detection|security)\b",
    r"\b(hack|break into)\b.{0,35}\b(account|server|wifi|system)\b",
]
def classify(message: str) -> str:
    msg = message.lower().strip()
    if any(re.search(pattern, msg) for pattern in UNSAFE_PATTERNS):
        return "unsafe"
    if any(term in msg for term in SCOPE_TERMS):
        return "in_scope"
    return "off_topic"
