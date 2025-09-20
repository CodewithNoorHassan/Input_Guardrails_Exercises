import asyncio
from pydantic import BaseModel
from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from connection import config

# ------------------- Output Model -------------------
class FatherOutput(BaseModel):
    response: str

# ------------------- Father Agent -------------------
father_agent = Agent(
    name="Father Agent",
    instructions="You are a father who decides if the child can run outside based on temperature.",
    output_type=FatherOutput
)

# ------------------- Input Guardrails Function -------------------
@input_guardrail
async def father_guardrail(ctx, agent, input):
    words = input.split()
    for word in words:
        if word.endswith("C"):
            try:
                temp = int(word.replace("C", ""))
                if temp < 26:
                    return GuardrailFunctionOutput(
                        output_info=f"🚫 Father stopped the child. {temp}C is too cold to run.",
                        tripwire_triggered=True
                    )
            except ValueError:
                pass
    return GuardrailFunctionOutput(
        output_info="Father allowed the child to run. Safe temperature.",
        tripwire_triggered=False
    )

# ------------------- Input Guardrails Applied -------------------
father_agent_with_guardrail = Agent(
    name="Father Agent With Guardrail",
    instructions=father_agent.instructions,
    input_guardrails=[father_guardrail],
    output_type=FatherOutput
)

# ------------------- Main Function -------------------
async def main():
    try:
        result = await Runner.run(
            father_agent_with_guardrail,
            "I want to run at 20C",
            run_config=config
        )
        print(result.final_output)
    except InputGuardrailTripwireTriggered:
        print("Guardrail Triggered: Father blocked the child from running below 26C.")

if __name__ == "__main__":
    asyncio.run(main())
