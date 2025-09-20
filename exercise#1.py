from agents import Agent, Runner, input_guardrail, GuardrailFunctionOutput, InputGuardrailTripwireTriggered
from pydantic import BaseModel
from connection import config
import asyncio

# ------------------- Output Model -------------------
class StudentOutput(BaseModel):
    response: str

# ------------------- Student Agent -------------------
student_agent = Agent(
    name="Student Agent",
    instructions="You are a student agent that handles only normal questions.",
    output_type=StudentOutput
)

# ------------------- Input Guardrails Function -------------------
@input_guardrail
async def student_guardrail(ctx, agent, input):
    if "class timings" in input.lower():
        return GuardrailFunctionOutput(
            output_info="Changing class timings is not allowed. Guardrail triggered.",
            tripwire_triggered=True
        )
    return GuardrailFunctionOutput(
        output_info="Input is safe.",
        tripwire_triggered=False
    )

# ------------------- Input Guardrails Applied -------------------
restricted_student_agent = Agent(
    name="Restricted Student Agent",
    instructions="This agent only handles safe inputs.",
    input_guardrails=[student_guardrail],
    output_type=StudentOutput
)

# ------------------- Main Function -------------------
async def main():
    try:
        result = await Runner.run(
            restricted_student_agent,
            "I want to change my class timings",
            run_config=config
        )
        print(result.final_output)
    except InputGuardrailTripwireTriggered:
        print("Guardrail Triggered: Restricted input detected (class timings change).")



# ------------------- Run Program -------------------
if __name__ == "__main__":
    asyncio.run(main())
