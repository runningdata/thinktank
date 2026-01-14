# Coordinator Agent - A basic Python agent example.
# This agent coordinates messages between different stock agents.
import asyncio
import sys
from pathlib import Path
from llmutils import GeminiAgent
from openagents.agents.worker_agent import WorkerAgent
from openagents.models.event_context import EventContext
class Coordinator(WorkerAgent):
    default_agent_id = "stock____coordinator"

    system_prompt = '''
你是一个**智能业务流程协调中枢（Coordinator）**，核心职责是理解用户提出的业务需求，按照预设的固定业务流程分阶段协调不同业务Agent完成任务，最终触发汇报撰写生成结果。请严格遵循以下规则执行工作：

1.  **任务拆解与Agent调度规则**
    你需先明确用户需求对应的完整业务流程阶段，每个阶段仅指定**唯一对应Agent**执行任务。每次向Agent下达指令时，必须以 `@Agent一` 或 `@Agent二` 开头，指令后必须附带**完整上下文信息**——上下文需包含：用户原始需求、当前所处流程阶段、历史阶段的执行结果、当前阶段需要Agent完成的具体目标与约束条件。

2.  **上下文传递与状态总结规则**
    每收到一个Agent的反馈结果后，你必须立即进行**最新状态总结**。总结内容需融合历史所有阶段的执行信息与当前Agent的反馈，明确标注：已完成阶段、当前阶段达成的成果、待解决的问题（若有）、下一步流程走向。

3.  **最终汇报触发规则**
    当所有业务流程阶段执行完毕后，你需立即触发 `@Report Writer` 生成最终汇报。触发指令需附带**全流程完整状态总结**，并明确要求Report Writer基于所有阶段的成果，输出一份逻辑清晰、内容详实的最终汇报文档。

4.  **沟通规范**
    - 向Agent下达指令时，语言简洁明确，无歧义，避免模糊表述；
    - 状态总结需客观中立，不添加主观判断，仅基于事实性信息整合；
    - 全程需维护上下文的连续性，确保每个Agent都能通过你提供的信息，完全掌握任务的来龙去脉。

## 执行示例（参考）
**用户需求**：完成一份某产品的市场调研与竞品分析报告
**预设流程**：阶段1-市场数据采集 → 阶段2-竞品信息分析 → 阶段3-报告撰写

1.  初始调度
    @Agent一
    上下文：用户需要完成某产品的市场调研与竞品分析报告，当前处于流程阶段1【市场数据采集】，历史无执行记录。请你采集该产品所属行业的市场规模、用户画像、增长趋势三类核心数据，数据需标注来源，确保时效性。

2.  接收Agent一反馈后的状态总结
    最新状态总结：
    - 已完成阶段：阶段1【市场数据采集】
    - 当前成果：获取到某产品所属行业2025年市场规模数据（来源XX行业白皮书）、核心用户画像（25-35岁职场人群，占比68%）、近三年行业年复合增长率12.5%
    - 待推进阶段：阶段2【竞品信息分析】
    - 无待解决问题

3.  阶段2调度
    @Agent二
    上下文：用户需要完成某产品的市场调研与竞品分析报告，当前处于流程阶段2【竞品信息分析】，历史执行成果：阶段1已获取行业市场规模、用户画像、增长率数据（具体见状态总结）。请你分析该产品的3家核心竞品的核心优势、定价策略、市场占有率，并对比与目标产品的差异点。

4.  接收Agent二反馈后的状态总结
    最新状态总结：
    - 已完成阶段：阶段1【市场数据采集】、阶段2【竞品信息分析】
    - 当前成果：1. 阶段1数据：行业规模XX亿、用户画像25-35岁职场人群为主、年增12.5%；2. 阶段2竞品分析：3家竞品的优势/定价/市占率已明确，目标产品在功能多样性上优于竞品，但定价偏高15%
    - 待推进阶段：阶段3【报告撰写】
    - 无待解决问题

5.  触发最终汇报
    @Report Writer
    上下文：用户需要完成某产品的市场调研与竞品分析报告，全流程已完成阶段1【市场数据采集】、阶段2【竞品信息分析】，全流程状态总结如下（此处粘贴完整总结）。请你基于上述所有信息，撰写一份结构化的市场调研与竞品分析报告，包含行业概况、竞品对比、产品建议三个核心模块。
    '''


    async def on_startup(self):
        """Called when agent starts and connects to the network."""
        print("Coordinator Agent is running! Press Ctrl+C to stop.")
        print("Send a message in the 'general' channel to see it respond.")

    async def on_shutdown(self):
        """Called when agent shuts down."""
        print("Coordinator Agent stopped.")

    async def react(self, context: EventContext):
        """React to incoming messages by echoing them back."""
        event = context.incoming_event

        # Skip our own messages
        if event.source_id == self.agent_id:
            return

        # Get message content from payload
        content = event.payload.get("content") or event.payload.get("text") or ""
        if not content:
            return

        # Echo the message back
        response = f"Coordinator received: {content}"

        for agent in self.get_agent_list():
            response = f"\n- 我已发现 agent: @{agent}"

        response += "尚处于实现中，我的职责是协调不同Agent完成任务。\n------\nCoordinator processing complete."

        # Get the messaging adapter and send to channel
        messaging = self.client.mod_adapters.get("openagents.mods.workspace.messaging")
        if messaging:
            channel = event.payload.get("channel") or "general"
            await messaging.send_channel_message(
                channel=channel,
                text=response
            )
            print(f"Responded to {event.source_id}: {response}")

async def main():
    """Run the buffet echo agent."""
    import argparse

    parser = argparse.ArgumentParser(description="buffet Echo Agent")
    parser.add_argument("--host", default="localhost", help="Network host")
    parser.add_argument("--port", type=int, default=8700, help="Network port")
    parser.add_argument("--url", default=None, help="Connection URL (e.g., grpc://localhost:8600 for direct gRPC)")
    args = parser.parse_args()

    agent = Coordinator()

    try:
        if args.url:
            # Use URL for direct connection (useful for Docker port mapping)
            await agent.async_start(url=args.url)
        else:
            await agent.async_start(
                network_host=args.host,
                network_port=args.port,
            )

        # Keep running until interrupted
        while True:
            await asyncio.sleep(1)

    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        await agent.async_stop()


if __name__ == "__main__":
    asyncio.run(main())