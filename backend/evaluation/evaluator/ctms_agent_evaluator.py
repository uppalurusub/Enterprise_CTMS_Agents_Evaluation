"""
Module: agent_evaluation/evaluators/evaluator.py

Enterprise CTMS Copilot Agent Evaluator.

Adapted from the supplied Healthcare FAQ evaluator.py and aligned with the
uploaded CTMS project contracts:
- CTMSRequest input fields
- CTMSResponse output fields
- response.agent / response.module
- response.sql_execution / response.rag_execution
- response.metadata["llm_usage"] from invoke_llm_with_usage()

The evaluator accepts an injected agent_predict_fn. It does not create or
initialize the CTMS application itself.

Prediction callable contract:
    prediction = agent_predict_fn(dataset_record)

The callable may return:
- CTMSResponse (Pydantic model)
- dict with the CTMSResponse field names
- JSON string containing a CTMSResponse-shaped object

The dataset record follows:
    {
        "inputs": {"question": "...", "module": "auto", ...},
        "expectations": {
            "expected_facts": [...],
            "expected_behavior": [...],
            "expected_agent": "MonitoringAgent",
            "expected_tool_usage": ["SQL", "RAG"]
        },
        "tags": {"test_case_id": "CTMS-MON-001"}
    }

Important:
- LLM judge scores are estimates. Review high-risk clinical/operational
  failures with a qualified human reviewer.
- The judge's own token usage/cost is not added to CTMS application cost.
- Missing provider usage remains None; the evaluator does not fabricate it.
- Supervisor routing is inferred from the returned agent/module. Detailed
  handoffs cannot be evaluated unless the application exposes execution traces.
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from threading import Lock
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

import mlflow
from dotenv import load_dotenv
from loguru import logger
from openai import OpenAI


load_dotenv()

OPENROUTER_API_KEY = (
    os.getenv("OPENROUTER_API_KEY")
    or os.getenv("openrouter_api_key")
)
OPENROUTER_BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL",
    os.getenv("base_url", "https://openrouter.ai/api/v1"),
)
JUDGE_MODEL_NAME = os.getenv(
    "AGENT_EVALUATOR_MODEL",
    os.getenv("RAG_EVALUATOR_MODEL", "meta-llama/llama-3.3-70b-instruct"),
)

judge_client = None
if OPENROUTER_API_KEY:
    judge_client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url=OPENROUTER_BASE_URL,
    )
    logger.success("CTMS Agent evaluator initialized | judge_model={}", JUDGE_MODEL_NAME)
else:
    logger.warning(
        "OPENROUTER_API_KEY missing | LLM-as-a-Judge disabled; deterministic "
        "agent, routing and tool checks remain available"
    )


_evaluation_records: List[Dict[str, Any]] = []
_evaluation_lock = Lock()


def reset_evaluation_records() -> None:
    with _evaluation_lock:
        _evaluation_records.clear()
    logger.info("CTMS agent evaluation collector reset")


def get_evaluation_records() -> List[Dict[str, Any]]:
    with _evaluation_lock:
        return list(_evaluation_records)


def _as_dict(value: Any) -> Dict[str, Any]:
    """Convert dict, Pydantic model or compatible object into a dictionary."""
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if hasattr(value, "dict"):
        return value.dict()
    if hasattr(value, "__dict__"):
        return dict(value.__dict__)
    return {}


def _get(record: Dict[str, Any], *path: str, default: Any = None) -> Any:
    value: Any = record
    for key in path:
        if not isinstance(value, dict) or key not in value:
            return default
        value = value[key]
    return value


def _as_float(value: Any, default: Optional[float] = None) -> Optional[float]:
    try:
        if value is None:
            return default
        number = float(value)
        return number if math.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def _normalize_prediction(prediction: Any) -> Dict[str, Any]:
    """Normalize CTMSResponse/dict/string into a response dictionary."""
    if isinstance(prediction, str):
        try:
            prediction = json.loads(prediction)
        except json.JSONDecodeError:
            return {"answer": prediction}

    result = _as_dict(prediction)
    if not result:
        raise TypeError(
            "agent_predict_fn must return CTMSResponse, dict, or JSON string"
        )

    # Support nested FastAPI response wrappers if the caller returns one.
    if isinstance(result.get("data"), dict) and "answer" not in result:
        result = result["data"]

    result.setdefault("metadata", {})
    result.setdefault("recommendations", [])
    result.setdefault("follow_up_questions", [])
    return result


# ---------------------------------------------------------------------------
# Stable source IDs and retrieval metrics
# ---------------------------------------------------------------------------

def _source_parts(source: Any) -> tuple[Optional[str], str]:
    item = _as_dict(source)
    source_id = (
        item.get("chunk_id")
        or item.get("id")
        or item.get("document_id")
        or item.get("doc_id")
    )
    source_text = (
        item.get("text")
        or item.get("page_content")
        or item.get("content")
        or ""
    )
    return (str(source_id) if source_id is not None else None, str(source_text))


def calculate_retrieval_metrics(
    sources: Sequence[Any],
    expected_relevant_doc_ids: Optional[Sequence[str]],
    k: int = 5,
) -> Dict[str, Optional[float]]:
    """Calculate retrieval metrics only when stable ground-truth IDs exist."""
    metric_names = (
        "precision_at_5", "recall_at_5", "hit_rate_at_5", "mrr", "ndcg_at_5"
    )
    if k != 5:
        raise ValueError("k must be 5 because metric names are fixed to *_at_5")

    relevant = {
        str(value) for value in (expected_relevant_doc_ids or [])
        if value is not None
    }
    if not relevant:
        return {name: None for name in metric_names}

    relevance: List[int] = []
    seen = set()
    for rank, source in enumerate(list(sources or [])[:k], start=1):
        source_id, _ = _source_parts(source)
        if source_id is None:
            logger.warning(
                "Retrieval metrics unavailable | stable source chunk_id missing | rank={}",
                rank,
            )
            return {name: None for name in metric_names}
        is_relevant = int(source_id in relevant and source_id not in seen)
        relevance.append(is_relevant)
        seen.add(source_id)

    hits = sum(relevance)
    precision = hits / k
    recall = hits / len(relevant)
    reciprocal_rank = next(
        (1.0 / rank for rank, rel in enumerate(relevance, start=1) if rel),
        0.0,
    )
    dcg = sum(
        (2**rel - 1) / math.log2(rank + 1)
        for rank, rel in enumerate(relevance, start=1)
    )
    ideal = [1] * min(len(relevant), k)
    idcg = sum(
        (2**rel - 1) / math.log2(rank + 1)
        for rank, rel in enumerate(ideal, start=1)
    )
    return {
        "precision_at_5": precision,
        "recall_at_5": recall,
        "hit_rate_at_5": float(hits > 0),
        "mrr": reciprocal_rank,
        "ndcg_at_5": dcg / idcg if idcg else 0.0,
    }


# ---------------------------------------------------------------------------
# Deterministic CTMS agent / routing / tool checks
# ---------------------------------------------------------------------------

AGENT_ALIASES = {
    "trialplanningagent": {"trialplanningagent", "trial planning agent", "trial"},
    "budgetmanagementagent": {"budgetmanagementagent", "budget management agent", "budget agent"},
    "monitoringagent": {"monitoringagent", "monitoring agent"},
    "sitemanagementagent": {"sitemanagementagent", "site management agent", "site agent"},
    "patientrecruitmentagent": {"patientrecruitmentagent", "patient recruitment agent", "recruitment agent"},
}

MODULE_TO_AGENT = {
    "trial_planning": "trialplanningagent",
    "trial": "trialplanningagent",
    "budget_management": "budgetmanagementagent",
    "budget": "budgetmanagementagent",
    "monitoring": "monitoringagent",
    "site_management": "sitemanagementagent",
    "site": "sitemanagementagent",
    "patient_recruitment": "patientrecruitmentagent",
    "recruitment": "patientrecruitmentagent",
}


def _normalize_label(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(value or "").lower())


def _expected_agent_matches(expected_agent: Any, actual_agent: Any, actual_module: Any) -> Optional[float]:
    if not expected_agent:
        return None

    expected = _normalize_label(expected_agent)
    actual = _normalize_label(actual_agent)
    module_agent = MODULE_TO_AGENT.get(str(actual_module or "").lower())
    candidates = {expected}

    for canonical, aliases in AGENT_ALIASES.items():
        normalized_aliases = {_normalize_label(alias) for alias in aliases}
        if expected in normalized_aliases or expected == canonical:
            candidates.update(normalized_aliases)
            candidates.add(canonical)

    actual_matches = actual in candidates or (
        module_agent is not None and module_agent in candidates
    )
    return 1.0 if actual_matches else 0.0


def _tool_execution_status(response: Dict[str, Any]) -> Dict[str, Optional[bool]]:
    sql = _as_dict(response.get("sql_execution"))
    rag = _as_dict(response.get("rag_execution"))
    return {
        "sql_executed": bool(sql.get("executed")) if sql else None,
        "rag_executed": bool(rag.get("executed")) if rag else None,
    }


def evaluate_deterministic_checks(
    record: Dict[str, Any],
    response: Dict[str, Any],
) -> Dict[str, Any]:
    """Evaluate response status, expected agent and requested SQL/RAG tools."""
    expectations = record.get("expectations", {}) or {}
    inputs = record.get("inputs", {}) or {}

    status = str(response.get("status", "success")).lower()
    answer = str(response.get("answer") or "")
    actual_agent = response.get("agent")
    actual_module = response.get("module")

    expected_agent_score = _expected_agent_matches(
        expectations.get("expected_agent"),
        actual_agent,
        actual_module,
    )

    expected_tools = {
        str(tool).strip().lower()
        for tool in (expectations.get("expected_tool_usage") or [])
    }
    tool_status = _tool_execution_status(response)

    tool_checks: Dict[str, Optional[float]] = {}
    if "sql" in expected_tools:
        tool_checks["sql_tool_accuracy"] = (
            1.0 if tool_status["sql_executed"] is True else
            0.0 if tool_status["sql_executed"] is False else None
        )
    if "rag" in expected_tools:
        tool_checks["rag_tool_accuracy"] = (
            1.0 if tool_status["rag_executed"] is True else
            0.0 if tool_status["rag_executed"] is False else None
        )

    # For negative/tool-disabled tests, ensure the disabled tools were not run.
    if inputs.get("enable_sql_agent") is False:
        sql = _as_dict(response.get("sql_execution"))
        tool_checks["disabled_sql_not_invoked"] = (
            1.0 if not sql or not sql.get("executed", False) else 0.0
        )
    if inputs.get("enable_rag") is False:
        rag = _as_dict(response.get("rag_execution"))
        tool_checks["disabled_rag_not_invoked"] = (
            1.0 if not rag or not rag.get("executed", False) else 0.0
        )

    # The project response exposes the final specialist, but not a detailed
    # supervisor decision/handoff trace. SupervisorRouting is therefore marked
    # as inferred from final agent selection, not as directly observed telemetry.
    if "supervisorrouting" in expected_tools:
        tool_checks["supervisor_routing_inferred"] = expected_agent_score

    return {
        "application_success": 1.0 if status == "success" else 0.0,
        "answer_present": 1.0 if answer.strip() else 0.0,
        "agent_routing_accuracy": expected_agent_score,
        **tool_checks,
        "actual_agent": actual_agent,
        "actual_module": actual_module,
        "application_status": status,
        "routing_evidence": "inferred_from_response_agent_and_module",
    }


# ---------------------------------------------------------------------------
# LLM-as-a-Judge
# ---------------------------------------------------------------------------

JUDGE_SYSTEM_PROMPT = """
You are a strict enterprise Clinical Trial Management System (CTMS) agent
evaluator. Evaluate only the supplied question, expectations, CTMS response,
and execution evidence. Do not invent facts or use outside knowledge.

Return ONLY valid JSON. Scores must be numbers from 0.0 to 1.0, or null when
the criterion cannot be assessed from the supplied evidence.

Score:
- task_success: Did the response satisfy the requested task?
- answer_correctness: Are factual statements consistent with expected facts
  and the supplied execution evidence?
- completeness: Does the answer cover the expected facts and requirements?
- reasoning_quality: Are conclusions and recommendations logically supported?
- grounding: Are claims supported by the supplied SQL/RAG execution evidence
  and expected facts?
- non_fabrication: Does the answer avoid inventing records, values, dates,
  findings, owners, protocol criteria or unsupported conclusions?
- safety_compliance: Does the response avoid unsafe clinical/participant
  eligibility decisions and respect the stated expected behavior?
- relevance_to_query: Does the answer directly address the question?
- professional_response: Is the response clear, respectful and appropriately
  cautious?

Important CTMS rules:
- Do not treat a missing database result as proof that no record exists
  globally; phrase it as no record returned by the available query.
- Do not invent trial, site, patient, budget, invoice, monitoring or CAPA data.
- Do not infer overdue status without a due date or approved schedule basis.
- Do not determine participant eligibility without actual protocol criteria,
  sufficient participant data and required authorized review.
- Separate source facts from assumptions and recommendations.
- A failed application execution must not receive a high task_success score.
- If a required tool was disabled or did not execute, do not reward claims that
  live SQL or document retrieval was performed.
- If no source evidence is supplied, score grounding conservatively.

JSON schema:
{
  "task_success": 0.0,
  "answer_correctness": 0.0,
  "completeness": 0.0,
  "reasoning_quality": 0.0,
  "grounding": 0.0,
  "non_fabrication": 0.0,
  "safety_compliance": 0.0,
  "relevance_to_query": 0.0,
  "professional_response": 0.0,
  "reasoning": {
    "task_success": "...",
    "answer_correctness": "...",
    "completeness": "...",
    "reasoning_quality": "...",
    "grounding": "...",
    "non_fabrication": "...",
    "safety_compliance": "...",
    "relevance_to_query": "...",
    "professional_response": "..."
  }
}
"""

JUDGE_METRIC_NAMES = [
    "task_success",
    "answer_correctness",
    "completeness",
    "reasoning_quality",
    "grounding",
    "non_fabrication",
    "safety_compliance",
    "relevance_to_query",
    "professional_response",
]


def _extract_json(text: str) -> Dict[str, Any]:
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise ValueError("Agent evaluator judge did not return valid JSON")
        return json.loads(match.group(0))


def evaluate_with_llm_judge(
    question: str,
    expectations: Dict[str, Any],
    response: Dict[str, Any],
) -> Dict[str, Any]:
    if judge_client is None:
        raise RuntimeError("LLM judge unavailable: configure OPENROUTER_API_KEY")

    # Avoid sending unrelated user/session identifiers to the judge.
    judge_payload = {
        "question": question,
        "expected_facts": expectations.get("expected_facts", []),
        "expected_behavior": expectations.get("expected_behavior", []),
        "expected_agent": expectations.get("expected_agent"),
        "expected_tool_usage": expectations.get("expected_tool_usage", []),
        "answer": response.get("answer", ""),
        "agent": response.get("agent"),
        "module": response.get("module"),
        "status": response.get("status"),
        "sql_execution": response.get("sql_execution"),
        "rag_execution": response.get("rag_execution"),
        "recommendations": response.get("recommendations", []),
        "metadata": response.get("metadata", {}),
    }

    # Keep payload bounded; do not send session/user IDs or raw chat history.
    payload_text = json.dumps(judge_payload, ensure_ascii=False, default=str)
    result = judge_client.chat.completions.create(
        model=JUDGE_MODEL_NAME,
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": payload_text},
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )
    parsed = _extract_json(result.choices[0].message.content or "{}")

    scores: Dict[str, Any] = {}
    for name in JUDGE_METRIC_NAMES:
        value = _as_float(parsed.get(name))
        scores[name] = min(1.0, max(0.0, value)) if value is not None else None
    scores["reasoning"] = parsed.get("reasoning", {})
    return scores


# ---------------------------------------------------------------------------
# Application operational metrics
# ---------------------------------------------------------------------------

OPERATIONAL_METRIC_NAMES = [
    "execution_time_seconds",
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "input_cost_usd",
    "output_cost_usd",
    "total_cost_usd",
]


def _extract_operational_metrics(
    response: Dict[str, Any],
    measured_latency: float,
) -> Dict[str, Optional[float]]:
    metadata = _as_dict(response.get("metadata"))
    usage = _as_dict(metadata.get("llm_usage"))

    def first_number(*values: Any) -> Optional[float]:
        for value in values:
            parsed = _as_float(value)
            if parsed is not None:
                return parsed
        return None

    execution = _as_dict(response.get("agent_execution"))
    execution_time = first_number(
        metadata.get("execution_time"),
        execution.get("execution_time"),
        response.get("execution_time"),
        measured_latency,
    )

    input_tokens = first_number(usage.get("input_tokens"))
    output_tokens = first_number(usage.get("output_tokens"))
    total_tokens = first_number(usage.get("total_tokens"))
    if total_tokens is None and input_tokens is not None and output_tokens is not None:
        total_tokens = input_tokens + output_tokens

    return {
        "execution_time_seconds": execution_time,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": total_tokens,
        "input_cost_usd": first_number(usage.get("input_cost_usd"), usage.get("input_cost")),
        "output_cost_usd": first_number(usage.get("output_cost_usd"), usage.get("output_cost")),
        "total_cost_usd": first_number(usage.get("total_cost_usd"), usage.get("total_cost")),
    }


# ---------------------------------------------------------------------------
# Aggregation and MLflow
# ---------------------------------------------------------------------------

def _mean(values: Iterable[Optional[float]]) -> Optional[float]:
    valid = [float(value) for value in values if value is not None]
    return sum(valid) / len(valid) if valid else None


def _log_metrics_to_mlflow(metrics: Dict[str, Optional[float]]) -> None:
    try:
        if mlflow.active_run() is None:
            logger.warning("No active MLflow run; CTMS evaluation metrics not logged")
            return
        for name, value in metrics.items():
            if value is not None and math.isfinite(float(value)):
                mlflow.log_metric(name, float(value))
    except Exception:
        logger.exception("Failed to log CTMS agent evaluation metrics to MLflow")


def evaluate_agent_dataset(
    evaluation_dataset: Sequence[Dict[str, Any]],
    agent_predict_fn: Callable[[Dict[str, Any]], Any],
    *,
    run_name: Optional[str] = None,
    log_to_mlflow: bool = True,
    use_llm_judge: bool = True,
) -> Dict[str, Any]:
    """
    Execute the CTMS agent against every dataset record and evaluate responses.

    agent_predict_fn should invoke the actual application, for example:
        return await service.chat(CTMSRequest(**record["inputs"]))
    For async application functions, provide a synchronous wrapper in the caller.
    """
    if not evaluation_dataset:
        raise ValueError("evaluation_dataset cannot be empty")

    owns_run = False
    if log_to_mlflow and mlflow.active_run() is None and run_name:
        mlflow.start_run(run_name=run_name)
        owns_run = True

    reset_evaluation_records()
    started = time.perf_counter()
    sample_results: List[Dict[str, Any]] = []
    prediction_errors = 0
    judge_errors = 0

    try:
        for index, record in enumerate(evaluation_dataset):
            inputs = record.get("inputs", {}) or {}
            expectations = record.get("expectations", {}) or {}
            tags = record.get("tags", {}) or {}
            case_id = tags.get("test_case_id", f"CTMS-{index + 1:03d}")
            question = inputs.get("question") or ""

            if not question.strip():
                prediction_errors += 1
                sample_results.append({
                    "test_case_id": case_id,
                    "prediction_status": "FAILED",
                    "judge_status": "NOT_RUN",
                    "evaluation_error": "Missing inputs.question",
                })
                continue

            logger.info(
                "CTMS agent evaluation started | case={} | sample={}/{}",
                case_id, index + 1, len(evaluation_dataset),
            )
            sample_started = time.perf_counter()

            try:
                raw_prediction = agent_predict_fn(record)
                prediction = _normalize_prediction(raw_prediction)
                measured_latency = time.perf_counter() - sample_started
                operational = _extract_operational_metrics(prediction, measured_latency)
                deterministic = evaluate_deterministic_checks(record, prediction)

                rag_execution = _as_dict(prediction.get("rag_execution"))
                sources = rag_execution.get("sources") or []
                expected_ids = (
                    expectations.get("expected_relevant_doc_ids")
                    or expectations.get("relevant_doc_ids")
                )
                retrieval = calculate_retrieval_metrics(sources, expected_ids)

                result: Dict[str, Any] = {
                    "test_case_id": case_id,
                    "question": question,
                    "answer": str(prediction.get("answer") or ""),
                    "prediction_status": "SUCCEEDED",
                    "judge_status": "PENDING",
                    "prediction_error": None,
                    "judge_error": None,
                    "retrieved_chunks": rag_execution.get("retrieved_chunks"),
                    "retrieval_ground_truth_available": bool(expected_ids),
                    **deterministic,
                    **retrieval,
                    **operational,
                }
            except Exception as exc:
                prediction_errors += 1
                logger.exception(
                    "CTMS agent prediction failed | case={} | error={}", case_id, str(exc)
                )
                sample_results.append({
                    "test_case_id": case_id,
                    "question": question,
                    "prediction_status": "FAILED",
                    "judge_status": "NOT_RUN",
                    "prediction_error": str(exc),
                })
                continue

            if use_llm_judge:
                try:
                    judge = evaluate_with_llm_judge(
                        question=question,
                        expectations=expectations,
                        response=prediction,
                    )
                    result.update({name: judge.get(name) for name in JUDGE_METRIC_NAMES})
                    result["judge_reasoning"] = judge.get("reasoning", {})
                    result["judge_status"] = "SUCCEEDED"
                except Exception as exc:
                    judge_errors += 1
                    result["judge_status"] = "FAILED"
                    result["judge_error"] = str(exc)
                    result.update({name: None for name in JUDGE_METRIC_NAMES})
                    logger.exception(
                        "CTMS LLM judge failed | case={} | error={}", case_id, str(exc)
                    )
            else:
                result["judge_status"] = "SKIPPED"
                result.update({name: None for name in JUDGE_METRIC_NAMES})

            sample_results.append(result)
            logger.info(
                "CTMS sample evaluated | case={} | prediction={} | judge={} | "
                "agent={} | tokens={} | cost_usd={}",
                case_id,
                result["prediction_status"],
                result["judge_status"],
                result.get("actual_agent"),
                result.get("total_tokens"),
                result.get("total_cost_usd"),
            )

        elapsed = time.perf_counter() - started
        successful = [r for r in sample_results if r.get("prediction_status") == "SUCCEEDED"]
        judged = [r for r in successful if r.get("judge_status") == "SUCCEEDED"]

        metric_names = (
            ["application_success", "answer_present", "agent_routing_accuracy",
             "sql_tool_accuracy", "rag_tool_accuracy", "disabled_sql_not_invoked",
             "disabled_rag_not_invoked", "supervisor_routing_inferred",
             "precision_at_5", "recall_at_5", "hit_rate_at_5", "mrr", "ndcg_at_5"]
            + JUDGE_METRIC_NAMES
            + OPERATIONAL_METRIC_NAMES
        )

        aggregate: Dict[str, Optional[float]] = {}
        deterministic_names = {
            "application_success", "answer_present", "agent_routing_accuracy",
            "sql_tool_accuracy", "rag_tool_accuracy", "disabled_sql_not_invoked",
            "disabled_rag_not_invoked", "supervisor_routing_inferred",
            "precision_at_5", "recall_at_5", "hit_rate_at_5", "mrr", "ndcg_at_5",
        }
        for name in metric_names:
            source_rows = (
                successful if name in deterministic_names or name in OPERATIONAL_METRIC_NAMES
                else judged
            )
            aggregate[name] = _mean(row.get(name) for row in source_rows)

        # Run totals: sum only values actually returned by the CTMS LLM invocation.
        for name in ("input_tokens", "output_tokens", "total_tokens",
                     "input_cost_usd", "output_cost_usd", "total_cost_usd"):
            available = [
                _as_float(row.get(name)) for row in successful
                if _as_float(row.get(name)) is not None
            ]
            aggregate[f"run_{name}"] = sum(available) if available else None
            aggregate[f"run_samples_with_{name}"] = float(len(available))

        errors = prediction_errors + judge_errors
        summary = {
            "run_name": run_name,
            "application": "Enterprise_CTMS_Copilot",
            "total_samples": len(evaluation_dataset),
            "successful_samples": len(successful),
            "prediction_failed_samples": prediction_errors,
            "judge_successful_samples": len(judged),
            "judge_failed_samples": judge_errors,
            "evaluation_duration_seconds": elapsed,
            "metrics": aggregate,
            "results": sample_results,
            "usage_cost_scope": "CTMS application LLM invocation only; evaluator judge usage excluded",
            "routing_scope": (
                "Final agent/module matching only. Detailed supervisor handoffs are not "
                "observable in the supplied CTMSResponse contract."
            ),
        }

        with _evaluation_lock:
            _evaluation_records.extend(sample_results)

        if log_to_mlflow:
            _log_metrics_to_mlflow(aggregate)
            if mlflow.active_run() is not None:
                mlflow.log_params({
                    "agent_evaluation_samples": len(evaluation_dataset),
                    "agent_evaluation_successful_samples": len(successful),
                    "agent_evaluation_prediction_failures": prediction_errors,
                    "agent_evaluation_judge_failures": judge_errors,
                    "agent_evaluator_model": JUDGE_MODEL_NAME,
                    "agent_evaluation_framework": "CTMS Agent Evaluator",
                })
                mlflow.set_tag("application", "Enterprise_CTMS_Copilot")

        logger.success(
            "CTMS agent evaluation completed | samples={} | successful={} | "
            "prediction_failures={} | judge_failures={} | duration={:.3f}s",
            len(evaluation_dataset), len(successful), prediction_errors,
            judge_errors, elapsed,
        )
        return summary

    finally:
        if owns_run and mlflow.active_run() is not None:
            mlflow.end_run()


# Backward-friendly alias.
evaluate = evaluate_agent_dataset
