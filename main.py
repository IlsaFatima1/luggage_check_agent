

from agents import Agent, Runner, InputGuardrailTripwireTriggered, input_guardrail, GuardrailFunctionOutput, TResponseInputItem
from connect import config
from pydantic import BaseModel
import asyncio


class Luggage(BaseModel):
    reasoning: str
    isWeightExceed: bool


luggage_agent = Agent(
    name="Luggage Agent",
    instructions="You are an agent that keeps track of the weight of passenger luggage. If a customer carries more than 25kgs, say no to user politely.",
    output_type=Luggage
)


@input_guardrail
async def luggage_guardrail(ctx, agent: Agent, input: str | list[TResponseInputItem]) -> GuardrailFunctionOutput:
    result = await Runner.run(luggage_agent, input, run_config=config, context=ctx)
    print(result.final_output)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.isWeightExceed
    )


security_agent = Agent(
    name="Security Agent",
    instructions="You are a security agent. Your task is to check passengers before onboarding them to the plane.",
    input_guardrails=[luggage_guardrail],
    output_type=None  

)


async def main():
    try:
        result = await Runner.run(security_agent, "My luggage weight is 30kgs", run_config=config)
        print(result)
        print("Guardrail didn't trip.")

    except InputGuardrailTripwireTriggered:
        print("We can't check in with more than 25kgs.")


if __name__ == "__main__":
    asyncio.run(main())


