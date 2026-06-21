from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .config import Settings
from .llm import call_openai_responses


@dataclass(frozen=True)
class AgentResult:
    agent_name: str
    summary: str
    output: str
    next_steps: list[str]
    risk_level: str = "low"
    needs_approval: bool = False


@dataclass(frozen=True)
class Agent:
    name: str
    description: str
    system_prompt: str
    local_handler: Callable[[str], AgentResult]

    def run(self, message: str, settings: Settings) -> AgentResult:
        if settings.use_openai and settings.openai_api_key:
            output = call_openai_responses(
                settings.openai_api_key,
                settings.openai_model,
                self.system_prompt,
                message,
            )
            return AgentResult(
                agent_name=self.name,
                summary=f"{self.description} 已处理。",
                output=output,
                next_steps=["确认结果是否符合预期", "如需执行外部写入动作，先加审批"],
            )
        return self.local_handler(message)


def _research_handler(message: str) -> AgentResult:
    return AgentResult(
        agent_name="research_agent",
        summary="识别为调研/资料整理任务。",
        output=(
            "我会按这个结构处理：\n"
            "1. 明确调研目标和判断标准\n"
            "2. 收集来源：官网、公开资料、行业报告、竞品页面\n"
            "3. 输出对比表、结论和未验证风险\n\n"
            f"本次任务：{message}"
        ),
        next_steps=["接入浏览器或搜索 API", "设置来源可信度规则", "把结果写入报告或表格"],
    )


def _code_handler(message: str) -> AgentResult:
    return AgentResult(
        agent_name="code_agent",
        summary="识别为代码/系统搭建任务。",
        output=(
            "我会按这个结构处理：\n"
            "1. 读取现有项目结构\n"
            "2. 制定最小改动方案\n"
            "3. 修改代码并运行测试\n"
            "4. 汇总改动和验证结果\n\n"
            f"本次任务：{message}"
        ),
        next_steps=["接入代码执行沙箱", "增加 Git 分支策略", "增加测试和回滚记录"],
    )


def _document_handler(message: str) -> AgentResult:
    return AgentResult(
        agent_name="document_agent",
        summary="识别为文档/PPT/PDF任务。",
        output=(
            "我会按这个结构处理：\n"
            "1. 识别目标格式：Word、PPT、PDF、Markdown\n"
            "2. 提取或生成内容大纲\n"
            "3. 输出可编辑文件\n"
            "4. 渲染检查版式\n\n"
            f"本次任务：{message}"
        ),
        next_steps=["接入文档生成工具", "增加模板库", "加入渲染检查流程"],
    )


def _data_handler(message: str) -> AgentResult:
    return AgentResult(
        agent_name="data_agent",
        summary="识别为数据/表格/指标任务。",
        output=(
            "我会按这个结构处理：\n"
            "1. 读取数据源\n"
            "2. 清洗字段并检查异常\n"
            "3. 计算指标或生成图表\n"
            "4. 输出表格、结论和可复核口径\n\n"
            f"本次任务：{message}"
        ),
        next_steps=["接入 Excel/CSV 解析", "接入数据库只读账号", "增加指标口径配置"],
    )


def _ops_handler(message: str) -> AgentResult:
    return AgentResult(
        agent_name="ops_agent",
        summary="识别为业务系统/外部动作任务。",
        output=(
            "这类任务可能涉及发消息、写系统、创建审批或修改数据，默认需要你确认后才执行。\n\n"
            "建议流程：\n"
            "1. 先生成待执行动作清单\n"
            "2. 标出影响范围和风险\n"
            "3. 等你批准\n"
            "4. 再调用钉钉、飞书、邮件、CRM、ERP 或 n8n webhook\n\n"
            f"本次任务：{message}"
        ),
        next_steps=["接入 n8n webhook", "接入钉钉/飞书机器人", "增加人工审批按钮"],
        risk_level="high",
        needs_approval=True,
    )


def _general_handler(message: str) -> AgentResult:
    return AgentResult(
        agent_name="general_agent",
        summary="没有命中明确专业 agent，先由通用 agent 处理。",
        output=(
            "我会先把任务拆成：目标、输入、产出、限制、下一步动作。\n\n"
            f"目标草案：{message}\n\n"
            "如果你要让我真的执行，需要再接入对应工具或把任务路由到更具体的 agent。"
        ),
        next_steps=["补充目标产物", "选择对应专业 agent", "配置可调用工具"],
    )


AGENTS: dict[str, Agent] = {
    "research_agent": Agent(
        name="research_agent",
        description="调研、搜索、资料整理、竞品分析",
        system_prompt="你是研究 agent。输出要可验证，区分事实、推断和待确认事项。",
        local_handler=_research_handler,
    ),
    "code_agent": Agent(
        name="code_agent",
        description="代码、脚本、调试、系统搭建",
        system_prompt="你是代码 agent。先理解现有项目，再给出小步可验证的实现方案。",
        local_handler=_code_handler,
    ),
    "document_agent": Agent(
        name="document_agent",
        description="Word、PPT、PDF、报告和方案",
        system_prompt="你是文档 agent。输出结构清楚、适合交付，并关注版式和可编辑性。",
        local_handler=_document_handler,
    ),
    "data_agent": Agent(
        name="data_agent",
        description="Excel、CSV、指标、图表和数据分析",
        system_prompt="你是数据 agent。重视字段口径、异常值、可复核计算和清晰图表。",
        local_handler=_data_handler,
    ),
    "ops_agent": Agent(
        name="ops_agent",
        description="钉钉、飞书、邮件、日历、CRM、审批等外部动作",
        system_prompt="你是业务系统 agent。任何写入、发送、删除、付款和生产变更都必须先请求确认。",
        local_handler=_ops_handler,
    ),
    "general_agent": Agent(
        name="general_agent",
        description="通用任务拆解和澄清",
        system_prompt="你是通用 agent。先澄清目标和交付物，再建议下一步。",
        local_handler=_general_handler,
    ),
}
