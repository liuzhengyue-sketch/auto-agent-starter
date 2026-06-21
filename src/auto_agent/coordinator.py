from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import re
import uuid

from .agents import AGENTS, AgentResult
from .config import Settings
from .storage import TaskStore


@dataclass(frozen=True)
class CoordinatorResponse:
    task_id: str
    routed_to: str
    route_reason: str
    answer: str
    result: AgentResult


class Coordinator:
    def __init__(self, settings: Settings, store: TaskStore):
        self.settings = settings
        self.store = store

    def handle(self, message: str) -> CoordinatorResponse:
        agent_name, reason = route_message(message)
        agent = AGENTS[agent_name]
        result = agent.run(message, self.settings)
        task_id = str(uuid.uuid4())
        answer = format_answer(agent_name, reason, result)
        self.store.append(
            {
                "task_id": task_id,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "message": message,
                "routed_to": agent_name,
                "route_reason": reason,
                "result": asdict(result),
            }
        )
        return CoordinatorResponse(
            task_id=task_id,
            routed_to=agent_name,
            route_reason=reason,
            answer=answer,
            result=result,
        )


def route_message(message: str) -> tuple[str, str]:
    text = message.lower()
    rules = [
        (
            "document_agent",
            r"ppt|powerpoint|word|docx|pdf|报告|方案|文档|幻灯片|简历|合同",
            "命中文档、PPT、PDF 或报告关键词。",
        ),
        (
            "data_agent",
            r"excel|xlsx|csv|表格|数据|指标|图表|统计|分析|看板|报表",
            "命中数据、表格、指标或图表关键词。",
        ),
        (
            "code_agent",
            r"代码|程序|脚本|开发|搭建|部署|bug|接口|api|数据库|网站|应用|agent流程|agent",
            "命中代码、系统搭建、接口或 agent 流程关键词。",
        ),
        (
            "research_agent",
            r"调研|搜索|查找|竞品|市场|资料|名单|客户|线索|研究",
            "命中调研、搜索或资料整理关键词。",
        ),
        (
            "ops_agent",
            r"发送|发邮件|通知|钉钉|飞书|企业微信|日程|会议|审批|crm|erp|付款|删除|发布",
            "命中外部系统动作或高风险写入关键词。",
        ),
    ]
    for agent_name, pattern, reason in rules:
        if re.search(pattern, text):
            return agent_name, reason
    return "general_agent", "没有命中专门规则，先进入通用任务拆解。"


def format_answer(agent_name: str, reason: str, result: AgentResult) -> str:
    approval = "\n\n需要审批：是" if result.needs_approval else "\n\n需要审批：否"
    next_steps = "\n".join(f"- {step}" for step in result.next_steps)
    return (
        f"总控 agent 路由到：{agent_name}\n"
        f"路由原因：{reason}\n"
        f"风险级别：{result.risk_level}"
        f"{approval}\n\n"
        f"{result.summary}\n\n"
        f"{result.output}\n\n"
        f"建议下一步：\n{next_steps}"
    )
