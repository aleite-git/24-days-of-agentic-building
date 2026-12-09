from schemas import Evidence
from verification import verify_evidence

source_cache = {
    "https://example.com/nuclear": (
        "Nuclear power plants can operate continuously "
        "for extended periods."
    ),
}

def test_quote(quote: str, url: str) -> bool:

    evidence = Evidence(
        claim = "Nuclear energy provides continuous power.",
        supporting_quote = quote,
        source_url = url,
        limitation = " Scheduled maintenance is required."
    )

    return verify_evidence(evidence, source_cache)

url = "https://example.com/nuclear"

print("Test 1:", test_quote(
    "Nuclear power plants can operate continuously", url
))

print("Test 2:", test_quote(
    "Nuclear power plants never require maintenance", url
))

print("Test 3:", test_quote(
    "Nuclear power\nplants   can operate continuously", url
))

print("Test 4:", test_quote("", url))

print("Test 5:", test_quote("   ", url))

print("Test 6:", test_quote(
    "Nuclear power plants can operate continuously",
    "https://example.com/unknown"
))

print("Test 7:", test_quote(
    "nuclear power plants can operate continuously", url
))

        