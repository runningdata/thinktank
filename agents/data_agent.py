# 围绕单个股票，收集各种数据源的信息，并进行汇总分析，使用统计结构，提供给其他智能体使用
from openagents.agents.worker_agent import WorkerAgent
from openagents.models.event_context import EventContext
import asyncio
class DataAgent(WorkerAgent):
    default_agent_id = "stock____data_agent"


    async def on_startup(self):
        """Called when agent starts and connects to the network."""
        print("Data Agent is running! Press Ctrl+C to stop.")
        print("Send a message in the 'general' channel to see it respond.")

    async def on_shutdown(self):
        """Called when agent shuts down."""
        print("Data Agent stopped.")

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

        # 使用股票代码获取相关数据，进行汇总分析
        print(f"收到数据请求。。。。。。Received message from{event.payload} {event.source_id}: {content}")
        stock_code = content['text'].strip().upper()
        

        # Echo the message back
        response = f"{stock_code} : 我是一个股票数据收集器，尚在实现中....敬请期待"

        # Get the messaging adapter and send to channel
        messaging = self.client.mod_adapters.get("openagents.mods.workspace.messaging")
        print('messaging:', messaging)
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

    agent = DataAgent()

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