from dotenv import load_dotenv
from tools import read_webpage, SOURCE_CACHE
from budget import ResearchBudget

load_dotenv()

SOURCE_CACHE.clear()

budget = ResearchBudget(max_downloads=2)

valid_url = "https://en.wikipedia.org/wiki/Nanban_trade"
invalid_url = "https://httpbin.org/status/404"


print("\n--- TEST 1: SUCCESSFUL RETRIEVAL ---")

result = read_webpage(valid_url, budget)

assert result.success is True
assert result.url == valid_url
assert result.content
assert result.error is None
assert valid_url in SOURCE_CACHE
assert SOURCE_CACHE[valid_url] == result.content
assert budget.downloads == 1

print("PASS")


print("\n--- TEST 2: CACHE HIT ---")

cached = read_webpage(valid_url, budget)

assert cached.success is True
assert cached.content == result.content
assert cached.error is None
assert budget.downloads == 1

print("PASS")


print("\n--- TEST 3: HTTP ERROR ---")

failed = read_webpage(invalid_url, budget)

assert failed.success is False
assert failed.content is None
assert failed.error == "HTTP 404"
assert invalid_url not in SOURCE_CACHE
assert budget.downloads == 2

print("PASS")


print("\n--- TEST 4: EXHAUSTED BUDGET ---")

blocked = read_webpage(invalid_url, budget)

assert blocked.success is False
assert blocked.content is None
assert blocked.error == "Download budget exhausted."
assert budget.downloads == 2

print("PASS")


print("\nAll retrieval tests passed.")