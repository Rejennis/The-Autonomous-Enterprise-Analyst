from __future__ import annotations

from langgraph.graph import END, StateGraph

from aea.config import Settings
from aea.orchestration.state import AEAState
from aea.orchestration.nodes import (
    node_analyze_pdf,
    node_critique_memo,
    node_draft_memo,
    node_finalize,
    node_research_web,
    node_revise_memo,
    should_revise,
)


def build_graph(settings: Settings):
    graph = StateGraph(AEAState)

    graph.add_node("research_web", lambda s: node_research_web(s, settings=settings))
    graph.add_node("analyze_pdf", lambda s: node_analyze_pdf(s, settings=settings))
    graph.add_node("draft_memo", lambda s: node_draft_memo(s, settings=settings))
    graph.add_node("critique", lambda s: node_critique_memo(s, settings=settings))
    graph.add_node("revise", lambda s: node_revise_memo(s, settings=settings))
    graph.add_node("finalize", lambda s: node_finalize(s, settings=settings))

    graph.set_entry_point("research_web")
    graph.add_edge("research_web", "analyze_pdf")
    graph.add_edge("analyze_pdf", "draft_memo")
    graph.add_edge("draft_memo", "critique")
    graph.add_conditional_edges(
        "critique",
        lambda s: should_revise(s, settings=settings),
        {
            "revise": "revise",
            "finalize": "finalize",
        },
    )
    graph.add_edge("revise", "critique")
    graph.add_edge("finalize", END)

    return graph.compile()
