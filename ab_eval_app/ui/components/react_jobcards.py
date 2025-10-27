"""Inline React components rendered via st.components."""

from __future__ import annotations

import json
from textwrap import dedent
from typing import Sequence

import streamlit as st
import streamlit.components.v1 as components

from core.models import TopKItem

REACT_CDN = "https://unpkg.com/react@18/umd/react.production.min.js"
REACT_DOM_CDN = "https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"


def render_jobcards(
    user_id: str,
    baseline_date: str,
    challenger_date: str,
    baseline: Sequence[TopKItem],
    challenger: Sequence[TopKItem],
    height: int = 520,
) -> None:
    """Render baseline vs challenger job cards using a lightweight React view."""

    payload = {
        "userId": user_id,
        "baselineDate": baseline_date,
        "challengerDate": challenger_date,
        "baseline": [_serialize_item(item) for item in baseline],
        "challenger": [_serialize_item(item) for item in challenger],
    }

    html = dedent(
        """
        <div id="job-card-root"></div>
        <script crossorigin src="{react_cdn}"></script>
        <script crossorigin src="{react_dom_cdn}"></script>
        <style>
            .jobcard-shell {{
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 16px;
                font-family: 'Segoe UI', sans-serif;
                color: #111827;
            }}
            .jobcard-column h3 {{
                margin: 0 0 8px 0;
                font-size: 0.95rem;
                color: #0f172a;
            }}
            .jobcard {{
                border: 1px solid #d4d4d4;
                border-radius: 8px;
                padding: 12px;
                background: #fff;
                box-shadow: 0 1px 2px rgba(15, 23, 42, 0.08);
                display: grid;
                gap: 6px;
            }}
            .jobcard h4 {{
                margin: 0;
                font-size: 0.95rem;
            }}
            .jobcard .meta {{
                color: #475569;
                font-size: 0.85rem;
            }}
            .jobcard .score {{
                font-family: 'Fira Code', 'SFMono-Regular', Menlo, Monaco, Consolas, 'Liberation Mono', Courier, monospace;
                font-size: 0.85rem;
                background: #f1f5f9;
                padding: 2px 6px;
                border-radius: 4px;
                display: inline-block;
                width: fit-content;
            }}
            .jobcard .rank {{
                font-weight: 600;
                color: #1f2937;
            }}
            .jobcard .badge {{
                display: inline-block;
                padding: 2px 8px;
                border-radius: 999px;
                font-size: 0.7rem;
                font-weight: 600;
                background: #ecfdf5;
                color: #047857;
                border: 1px solid #bbf7d0;
            }}
            .jobcard .badge.miss {{
                background: #f8fafc;
                border-color: #e2e8f0;
                color: #475569;
            }}
        </style>
        <script>
            const data = {payload};
            const e = React.createElement;

            function HitBadge({{ label }}) {{
                const hit = Boolean(label);
                const text = hit ? 'Hit' : 'Miss';
                const className = hit ? 'badge' : 'badge miss';
                return e('span', {{ className }}, text);
            }}

            function JobCard(props) {{
                const item = props.item;
                return e(
                    'div',
                    {{ className: 'jobcard' }},
                    [
                        e('div', {{ key: 'rank', className: 'rank' }}, `#${{item.rank}}`),
                        e('h4', {{ key: 'title' }}, item.title || 'Unknown role'),
                        e('div', {{ key: 'company', className: 'meta' }}, item.company || 'Company'),
                        e('div', {{ key: 'score', className: 'score' }}, item.score.toFixed(3)),
                        e(HitBadge, {{ key: 'hit', label: item.label }}),
                        e('div', {{ key: 'jobid', className: 'meta' }}, `Job ID: ${{item.job_id}}`)
                    ]
                );
            }}

            function Column(props) {{
                return e(
                    'div',
                    {{ className: 'jobcard-column' }},
                    [
                        e(
                            'h3',
                            {{ key: 'header' }},
                            `${{props.title}} (Top ${{props.items.length}})`
                        ),
                        props.items.map((item) => e(JobCard, {{ key: `${{item.job_id}}-${{item.rank}}`, item }}))
                    ]
                );
            }}

            function JobCardApp() {{
                return e(
                    'div',
                    {{ className: 'jobcard-shell' }},
                    [
                        e(Column, {{
                            key: 'baseline',
                            title: `Baseline ${{data.baselineDate}}`,
                            items: data.baseline
                        }}),
                        e(Column, {{
                            key: 'challenger',
                            title: `Challenger ${{data.challengerDate}}`,
                            items: data.challenger
                        }})
                    ]
                );
            }}

            const root = ReactDOM.createRoot(document.getElementById('job-card-root'));
            root.render(e(JobCardApp));
        </script>
        """
    ).format(
        react_cdn=REACT_CDN,
        react_dom_cdn=REACT_DOM_CDN,
        payload=json.dumps(payload),
    )
    components.html(html, height=height, scrolling=True)



def _serialize_item(item: TopKItem) -> dict[str, object]:
    return {
        "job_id": item.job_id,
        "title": item.title,
        "company": item.company,
        "score": item.score,
        "label": int(item.label),
        "rank": int(item.rank),
    }


__all__ = ["render_jobcards"]
