from dataclasses import dataclass

@dataclass
class ResearchBudget:
    max_llm_calls: int = 20
    max_searches: int = 10
    max_downloads: int = 15

    llm_calls: int = 0
    searches: int = 0
    downloads: int =0 

    def consume_llm_call(self) -> bool:
        if self.llm_calls >= self.max_llm_calls:
            return False

        self.llm_calls += 1
        return True

    def consume_search(self) -> bool:

        if self.searches >= self.max_searches:
            return False

        self.searches += 1
        return True

    def consume_download(self) -> bool:

        if self.downloads >= self.max_downloads:
            return False 

        self.downloads += 1

        return True
