from dataclasses import dataclass, field
from typing import Any, Optional

@dataclass
class TrustReport:
    url: str
    company_name: str
    trust_score: int
    letter_grade: str
    summary: str
    pillars: dict[str, dict[str, Any]] = field(default_factory=dict)
    red_flags: list[str] = field(default_factory=list)
    verified_signals: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    sources: list[dict[str, str]] = field(default_factory=list)

@dataclass
class AgentState:
    url: str
    plan: Optional[dict[str, Any]] = None
    scraped_pages: list[dict[str, Any]] = field(default_factory=list)
    search_results: list[dict[str, Any]] = field(default_factory=list)
    report: Optional[TrustReport] = None
    error: Optional[str] = None
    step: str = "init"

    def to_dict(self) -> dict[str, Any]:
        return {
            "url": self.url,
            "plan": self.plan,
            "scraped_pages": self.scraped_pages,
            "search_results": self.search_results,
            "report": self.report.__dict__ if self.report else None,
            "error": self.error,
            "step": self.step,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AgentState":
        state = cls(
            url=data.get("url", ""),
            plan=data.get("plan"),
            scraped_pages=data.get("scraped_pages", []),
            search_results=data.get("search_results", []),
            error=data.get("error"),
            step=data.get("step", "init"),
        )
        rep = data.get("report")
        if rep:
            state.report = TrustReport(**rep)
        return state
