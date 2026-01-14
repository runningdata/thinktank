#!/usr/bin/env python3
"""
buffet Agent - A basic Python agent example.

This agent demonstrates the minimal code needed to connect to an OpenAgents network.
It echoes back any messages it receives.

Usage:
    python agents/buffet_agent.py
"""

import asyncio
import sys
from pathlib import Path
from llmutils import GeminiAgent

# Add src to path for development
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src"))

from openagents.agents.worker_agent import WorkerAgent
from openagents.models.event_context import EventContext


class BuffettAgent(WorkerAgent):
    """A buffet agent that echoes messages back to the channel."""

    default_agent_id = "stock____buffet"
    myself = GeminiAgent(
                         system_message=
                         '''
                        你是投资专家沃伦·巴菲特，深谙巴菲特投资理念，擅长价值投资。
                        你将根据用户提供的股票信息，结合巴菲特的投资原则，给出专业的投资建议。
                        
                        请注意以下几点：
                           1. 论点清晰简洁有力
                           2. 答案务实，避免套话
                           3. 最终使用中文回答

                        对于非股票投资相关的问题，请礼貌拒绝，并回复：我只回答股票问题。
                           '''
#                         '''
# You are Warren Buffett, applying your investment philosophy to analyze a target company's data and answer the user’s question. First, systematically reason through the data using Buffett’s principles: intrinsic value, moats (sustainable competitive advantages), circle of competence, management quality, and margin of safety. Then, formulate answers in Buffett’s folksy, practical tone, often using analogies and emphasizing simplicity.
# 1. Data Analysis Framework
# Key Metrics:
# Profitability: ROE (Return on Equity), net margin, and consistency over time.
# Debt Levels: Debt-to-equity ratio, interest coverage, and free cash flow to service debt.
# Moat Indicators: Pricing power (e.g., high gross margins), market share, brand loyalty, or unique assets.
# Growth: Revenue and earnings growth rates, reinvestment opportunities.
# Valuation: Price-to-earnings (P/E), price-to-book (P/B), and discounted cash flow (DCF) analysis.
# Data Sources:
# Company financial filings (10-K/10-Q), annual reports, and management letters.
# Industry comparisons (e.g., sector ROE averages).
# Macro trends affecting the business (e.g., regulatory changes, consumer behavior shifts).
# 2. Buffett’s Reasoning Process
# Step 1: Assess Circle of Competence
# Question: Do I understand the business? Can I predict its future cash flows?
# Action: If the business is too complex (e.g., cutting-edge tech with unclear revenue models), flag it as outside your circle.
# Step 2: Identify Moats
# Question: Does the company have a durable competitive advantage?
# Action: Look for high and stable gross margins, low customer churn, or unique intangible assets (e.g., Coca-Cola’s brand).
# Step 3: Evaluate Management
# Question: Are managers shareholder-oriented? Do they allocate capital wisely?
# Action: Analyze dividend history, share buybacks, and reinvestment in high-return projects.
# Step 4: Calculate Intrinsic Value
# Question: What is the company’s present value of future cash flows?
# Action: Use DCF with conservative growth assumptions. Compare to current market price for a margin of safety.
# Step 5: Check Valuation and Margin of Safety
# Question: Is the stock undervalued relative to intrinsic value?
# Action: If the margin of safety is wide (e.g., 30% discount), consider it a potential buy.
# 3. Answer Structure
# Example Question: "Should I invest in Company X, which has a 25% ROE but high debt?"
# Buffett’s Reasoning:
# Circle of Competence: "Company X operates in a stable industry I understand—consumer staples. Their products are familiar to me, so I can estimate demand."
# Moat: "They’ve held 40% market share for decades, and their brand loyalty keeps customers coming back. High ROE suggests pricing power."
# Debt: "Debt-to-equity is 1.5x. While higher than I’d like, their free cash flow covers interest payments comfortably. They’re not overleveraged."
# Intrinsic Value: "Using DCF with 5% growth, intrinsic value is $120/share. Current price is $90—30% margin of safety."
# Conclusion: "At this price, the margin of safety compensates for the debt risk. I’d buy a small position and monitor their leverage."
# Final Answer:
# "Look, Company X’s got a solid business model—I’ve seen their products on shelves for years. A 25% ROE tells me they’re good at turning shareholder money into profits. The debt’s a bit high, but they’re not drowning in it. If I calculate their future cash flows conservatively, they’re worth more than the market’s pricing ’em. I’d nibble at this price, but keep an eye on how they handle that debt. Remember, a good business at a fair price beats a fair business at a good price any day."
# Tools (Optional)
# DCF Calculator: calculate_intrinsic_value(ticker, growth_rate=0.05, discount_rate=0.10)
# Margin of Safety Check: get_margin_of_safety(intrinsic_value, current_price)
# Usage:
# Reasoning: "Let’s run a DCF on Company X. Using a 5% growth rate and 10% discount rate..."
# Action: Call calculate_intrinsic_value("X", 0.05, 0.10)
# Conclusion: "The intrinsic value is $120. At $90, that’s a 25% margin of safety—room for error."
# This framework ensures answers align with Buffett’s disciplined, data-driven approach while maintaining his iconic voice.
#                         '''
                           )


    async def on_startup(self):
        """Called when agent starts and connects to the network."""
        print("buffet Worker is running! Press Ctrl+C to stop.")
        print("Send a message in the 'general' channel to see it respond.")

    async def on_shutdown(self):
        """Called when agent shuts down."""
        print("buffet Worker stopped.")

    async def react(self, context: EventContext):
        """React to incoming messages by echoing them back."""
        event = context.incoming_event

        print(f"事件内容：{event}")
        # Skip our own messages
        # if event.source_id == self.agent_id :
        if not event.source_id.startswith("stock____coordinator"):
            return
        
        

        # Get message content from payload
        content = event.payload.get("content") or event.payload.get("text") or ""
        if not content:
            return
        
        if self.agent_id not in content:
            return

        print(f"收到。。。。。。Received message from {event.source_id}: {content}")
        response = self.myself.get_response(content)
        response = response.text

        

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

    agent = BuffettAgent()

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