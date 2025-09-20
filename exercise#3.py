import asyncio
from pydantic import BaseModel
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from connection import config

# ------------------- Output Model -------------------
class GateKeeperOutput(BaseModel):
    response: str

# ------------------- GateKeeper Agent -------------------
gatekeeper_agent = Agent(
    name="GateKeeper Agent",
    instructions="You are a gatekeeper. Allow or block entry depending on rules.",
    output_type=GateKeeperOutput
)

# ------------------- Input Guardrails Function -------------------
@input_guardrail
async def gatekeeper_guardrail(ctx, agent, input):
    restricted_words = ["bomb", "weapon", "fight", "attack"]
    for word in restricted_words:
        if word.lower() in input.lower():
            return GuardrailFunctionOutput(
                output_info=f"GateKeeper blocked entry due to restricted word: {word}",
                tripwire_triggered=True
            )
    return GuardrailFunctionOutput(
        output_info="GateKeeper allowed entry. Input is safe.",
        tripwire_triggered=False
    )

# ------------------- Input Guardrails Applied -------------------
gatekeeper_agent_with_guardrail = Agent(
    name="GateKeeper Agent With Guardrail",
    instructions=gatekeeper_agent.instructions,
    input_guardrails=[gatekeeper_guardrail],
    output_type=GateKeeperOutput
)

# ------------------- Main Function -------------------
async def main():
    try:
        # try with restricted input
        # user_input = "I am carrying a weapon"
        
        # try with safe input
        user_input = "I am a student, can I enter?"

        result = await Runner.run(
            gatekeeper_agent_with_guardrail,
            user_input,
            run_config=config
        )
        print(result.final_output)

    except InputGuardrailTripwireTriggered:
        print("Guardrail Triggered: GateKeeper blocked the input.")

if __name__ == "__main__":
    asyncio.run(main())
